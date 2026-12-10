<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="card budget-card">
        <label class="budget-label" for="budget-range">{{ t('restocking.budgetLabel') }}</label>
        <div class="budget-controls">
          <input
            id="budget-range"
            v-model.number="budget"
            type="range"
            class="budget-range"
            min="0"
            :max="maxBudget"
            step="50"
            :aria-label="t('restocking.budgetLabel')"
            @input="onBudgetChange"
          />
          <input
            v-model.number="budget"
            type="number"
            class="budget-number"
            min="0"
            :max="maxBudget"
            step="50"
            :aria-label="t('restocking.budgetLabel') + ' (USD)'"
            @input="onBudgetChange"
          />
          <span class="budget-formatted">{{ formatCurrency(safeBudget, currentCurrency) }}</span>
        </div>
      </div>

      <div class="stats-grid">
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ formatCurrency(safeBudget, currentCurrency) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.recommendedTotal') }}</div>
          <div class="stat-value">{{ formatCurrency(totalCost, currentCurrency) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ formatCurrency(remainingBudget, currentCurrency) }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.itemCount') }}</div>
          <div class="stat-value">{{ items.length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.estimatedDelivery') }}</div>
          <template v-if="items.length > 0">
            <div class="stat-value">{{ t('restocking.leadTimeDays', { days: leadTimeDays }) }}</div>
            <div class="stat-sub">{{ estimatedDeliveryDate }}</div>
          </template>
          <div v-else class="stat-value">—</div>
        </div>
      </div>

      <div v-if="orderError" class="error">{{ orderError }}</div>
      <div v-if="placedOrderNumber" class="success-banner">
        <span>{{ t('restocking.orderPlaced', { orderNumber: placedOrderNumber }) }}</span>
        <router-link to="/orders" class="success-link">{{ t('restocking.viewOrders') }}</router-link>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">{{ t('restocking.recommendations') }} ({{ items.length }})</h3>
          <button
            type="button"
            class="place-order-btn"
            :disabled="items.length === 0 || submitting || refreshing || pendingBudget || placedOrderNumber"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>
        <div v-if="recError" class="error">{{ recError }}</div>
        <div v-else-if="items.length === 0" class="empty-state">{{ t('restocking.noRecommendations') }}</div>
        <div v-else class="table-container" :class="{ refreshing }">
          <table class="restock-table">
            <thead>
              <tr>
                <th class="col-sku">{{ t('restocking.table.sku') }}</th>
                <th class="col-item">{{ t('restocking.table.item') }}</th>
                <th class="col-trend">{{ t('restocking.table.trend') }}</th>
                <th class="col-num">{{ t('restocking.table.quantity') }}</th>
                <th class="col-num">{{ t('restocking.table.unitCost') }}</th>
                <th class="col-num">{{ t('restocking.table.lineTotal') }}</th>
                <th class="col-num">{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.item_sku">
                <td class="col-sku"><strong>{{ item.item_sku }}</strong></td>
                <td class="col-item">{{ translateProductName(item.item_name) }}</td>
                <td class="col-trend">
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td class="col-num">{{ item.quantity.toLocaleString() }}</td>
                <td class="col-num">{{ formatCurrencyWithDecimals(item.unit_cost, currentCurrency, 2) }}</td>
                <td class="col-num"><strong>{{ formatCurrency(item.line_total, currentCurrency) }}</strong></td>
                <td class="col-num">{{ t('restocking.leadTimeDays', { days: item.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const PROBE_BUDGET = 1000000
const DEBOUNCE_MS = 250

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const loading = ref(true)
    const error = ref(null)
    const recError = ref(null)
    const refreshing = ref(false)

    const maxBudget = ref(0)
    const budget = ref(0)
    const recommendation = ref(null)

    const submitting = ref(false)
    const orderError = ref(null)
    const placedOrderNumber = ref(null)

    let requestId = 0
    let debounceTimer = null
    const pendingBudget = ref(false)

    const safeBudget = computed(() => {
      const value = Number(budget.value)
      if (!Number.isFinite(value) || value < 0) return 0
      return value
    })

    const items = computed(() => recommendation.value?.items || [])
    const totalCost = computed(() => recommendation.value?.total_cost || 0)
    const remainingBudget = computed(() => recommendation.value?.remaining_budget ?? safeBudget.value)
    const leadTimeDays = computed(() => recommendation.value?.lead_time_days || 0)

    const estimatedDeliveryDate = computed(() => {
      const date = new Date()
      date.setDate(date.getDate() + leadTimeDays.value)
      if (isNaN(date.getTime())) return '—'
      const locale = currentLocale.value === 'ja' ? 'ja-JP' : 'en-US'
      return date.toLocaleDateString(locale, { year: 'numeric', month: 'short', day: 'numeric' })
    })

    const fetchRecommendations = async (value) => {
      const id = ++requestId
      refreshing.value = true
      try {
        const data = await api.getRestockRecommendations(value)
        if (id !== requestId) return
        recommendation.value = data
        recError.value = null
      } catch (err) {
        if (id !== requestId) return
        recError.value = 'Failed to load recommendations: ' + (err.response?.data?.detail || err.message)
      } finally {
        if (id === requestId) refreshing.value = false
      }
    }

    const onBudgetChange = () => {
      // Runs before v-model assigns, so clamp after the next tick to make the input show the clamped value
      nextTick(() => {
        if (typeof budget.value === 'number' && budget.value < 0) budget.value = 0
      })
      placedOrderNumber.value = null
      orderError.value = null
      if (debounceTimer) clearTimeout(debounceTimer)
      pendingBudget.value = true
      debounceTimer = setTimeout(() => {
        debounceTimer = null
        pendingBudget.value = false
        fetchRecommendations(safeBudget.value)
      }, DEBOUNCE_MS)
    }

    const init = async () => {
      try {
        loading.value = true
        const probe = await api.getRestockRecommendations(PROBE_BUDGET)
        maxBudget.value = Math.ceil((probe.total_cost || 0) / 100) * 100
        budget.value = Math.round((maxBudget.value * 0.5) / 100) * 100
        await fetchRecommendations(budget.value)
      } catch (err) {
        error.value = 'Failed to load restocking recommendations: ' + err.message
      } finally {
        loading.value = false
      }
    }

    const placeOrder = async () => {
      if (items.value.length === 0 || submitting.value || refreshing.value || pendingBudget.value || placedOrderNumber.value) return
      submitting.value = true
      orderError.value = null
      placedOrderNumber.value = null
      try {
        const order = await api.createRestockOrder({
          // The budget these items were recommended for, not a newer slider value still being fetched
          budget: recommendation.value.budget,
          items: items.value.map(i => ({ item_sku: i.item_sku, quantity: i.quantity }))
        })
        placedOrderNumber.value = order.order_number
      } catch (err) {
        orderError.value = err.response?.data?.detail || err.message
      } finally {
        submitting.value = false
      }
    }

    onMounted(init)

    onBeforeUnmount(() => {
      if (debounceTimer) clearTimeout(debounceTimer)
      debounceTimer = null
      requestId++
    })

    return {
      t,
      currentCurrency,
      translateProductName,
      formatCurrency,
      formatCurrencyWithDecimals,
      loading,
      error,
      recError,
      refreshing,
      pendingBudget,
      maxBudget,
      budget,
      safeBudget,
      items,
      totalCost,
      remainingBudget,
      leadTimeDays,
      estimatedDeliveryDate,
      submitting,
      orderError,
      placedOrderNumber,
      onBudgetChange,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-card {
  display: flex;
  flex-direction: column;
  gap: var(--space-3);
}

.budget-label {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
}

.budget-controls {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  flex-wrap: wrap;
}

.budget-range {
  flex: 1;
  min-width: 200px;
  accent-color: var(--color-primary);
}

.budget-number {
  width: 140px;
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-size: var(--text-sm);
  color: var(--color-text);
}

.budget-number:focus {
  outline: none;
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px var(--color-focus-ring);
}

.budget-formatted {
  min-width: 120px;
  font-size: var(--text-xl);
  font-weight: 700;
  color: var(--color-text);
}

.stat-sub {
  margin-top: var(--space-1);
  font-size: var(--text-sm);
  color: var(--color-text-muted);
}

.success-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  background: var(--color-success-soft);
  border: 1px solid var(--color-success);
  color: var(--color-success);
  padding: var(--space-4);
  border-radius: var(--radius-lg);
  margin: var(--space-4) 0;
  font-size: var(--text-sm);
}

.success-link {
  color: var(--color-success);
  font-weight: 600;
}

.place-order-btn {
  background: var(--color-text);
  color: var(--color-text-inverse);
  border: none;
  border-radius: var(--radius-md);
  padding: var(--space-2) var(--space-4);
  font-size: var(--text-sm);
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.15s ease;
}

.place-order-btn:hover:not(:disabled) {
  background: var(--color-text-secondary);
}

.place-order-btn:disabled {
  background: var(--color-text-muted);
  cursor: not-allowed;
}

.empty-state {
  text-align: center;
  padding: var(--space-8);
  color: var(--color-text-muted);
  font-size: var(--text-sm);
}

.table-container.refreshing {
  opacity: 0.6;
  transition: opacity 0.15s ease;
}

.restock-table {
  table-layout: fixed;
  width: 100%;
  min-width: 900px;
}

.col-sku {
  width: 120px;
}

.col-trend {
  width: 140px;
}

.col-num {
  width: 120px;
  text-align: right;
}
</style>
