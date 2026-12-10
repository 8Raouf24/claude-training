"""
Tests for restocking API endpoints (recommendations and submitted restock orders).
"""
import json
from datetime import datetime, timedelta

import pytest

import main
import mock_data


@pytest.fixture(autouse=True)
def isolated_submitted_orders(tmp_path, monkeypatch):
    """Write submitted orders to a temp file and start each test with none."""
    orders_file = tmp_path / "submitted_orders.json"
    monkeypatch.setattr(mock_data, "SUBMITTED_ORDERS_FILE", str(orders_file))
    saved = list(main.submitted_orders)
    main.submitted_orders.clear()
    yield orders_file
    main.submitted_orders.clear()
    main.submitted_orders.extend(saved)


class TestRestockRecommendations:
    """Test suite for the restock recommendations endpoint."""

    def test_recommendations_structure(self, client):
        """Test the shape of a recommendation response."""
        response = client.get("/api/restock/recommendations?budget=1000")
        assert response.status_code == 200

        data = response.json()
        for key in ["budget", "items", "total_cost", "remaining_budget", "lead_time_days"]:
            assert key in data

        for item in data["items"]:
            for key in ["item_sku", "item_name", "quantity", "unit_cost",
                        "line_total", "lead_time_days", "trend"]:
                assert key in item
            assert item["line_total"] == pytest.approx(item["quantity"] * item["unit_cost"])

    def test_zero_budget_returns_no_items(self, client):
        """Test that a zero budget recommends nothing."""
        data = client.get("/api/restock/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["lead_time_days"] == 0

    def test_large_budget_returns_all_candidates(self, client):
        """Test that an unlimited budget recommends every item with a demand gap."""
        forecasts = client.get("/api/demand").json()
        expected = {f["item_sku"] for f in forecasts if f["forecasted_demand"] > f["current_demand"]}

        data = client.get("/api/restock/recommendations?budget=1000000").json()
        assert {item["item_sku"] for item in data["items"]} == expected

        by_sku = {f["item_sku"]: f for f in forecasts}
        for item in data["items"]:
            forecast = by_sku[item["item_sku"]]
            assert item["quantity"] == forecast["forecasted_demand"] - forecast["current_demand"]
            assert item["trend"] != "decreasing"

    @pytest.mark.parametrize("budget", [50, 500, 1500, 2500, 3500])
    def test_total_within_budget(self, client, budget):
        """Test that recommendations never exceed the budget."""
        data = client.get(f"/api/restock/recommendations?budget={budget}").json()
        assert data["total_cost"] <= budget
        assert data["remaining_budget"] == pytest.approx(budget - data["total_cost"])
        assert data["lead_time_days"] == max((i["lead_time_days"] for i in data["items"]), default=0)

    def test_increasing_items_ranked_first(self, client):
        """Test that increasing-trend items come before stable ones, largest gap first."""
        items = client.get("/api/restock/recommendations?budget=1000000").json()["items"]
        trends = [item["trend"] for item in items]
        assert trends == sorted(trends, key=lambda t: {"increasing": 0, "stable": 1}[t])

        increasing = [item["quantity"] for item in items if item["trend"] == "increasing"]
        assert increasing == sorted(increasing, reverse=True)

    def test_negative_budget_rejected(self, client):
        """Test that a negative budget returns 400."""
        response = client.get("/api/restock/recommendations?budget=-1")
        assert response.status_code == 400
        assert "detail" in response.json()

    def test_missing_budget_rejected(self, client):
        """Test that the budget parameter is required."""
        response = client.get("/api/restock/recommendations")
        assert response.status_code == 422


class TestRestockOrders:
    """Test suite for submitting and listing restock orders."""

    def place_order(self, client, items, budget=1000000):
        return client.post("/api/restock-orders", json={"budget": budget, "items": items})

    def test_no_orders_initially(self, client):
        """Test that the list is empty before any order is placed."""
        response = client.get("/api/restock-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_order(self, client):
        """Test placing an order prices it from the forecast data."""
        response = self.place_order(client, [{"item_sku": "WDG-001", "quantity": 10}])
        assert response.status_code == 201

        order = response.json()
        assert order["status"] == "Submitted"
        assert order["order_number"].startswith("RST-")
        assert len(order["items"]) == 1

        forecast = next(f for f in client.get("/api/demand").json() if f["item_sku"] == "WDG-001")
        assert order["items"][0]["unit_cost"] == forecast["unit_cost"]
        assert order["total_value"] == pytest.approx(10 * forecast["unit_cost"])

    def test_lead_time_is_slowest_item(self, client):
        """Test that the order's lead time is the maximum across its items."""
        forecasts = {f["item_sku"]: f for f in client.get("/api/demand").json()}
        skus = ["WDG-001", "VLV-506", "FLT-405"]

        order = self.place_order(client, [{"item_sku": s, "quantity": 1} for s in skus]).json()
        assert order["lead_time_days"] == max(forecasts[s]["lead_time_days"] for s in skus)

        submitted = datetime.fromisoformat(order["submitted_date"])
        expected = datetime.fromisoformat(order["expected_delivery"])
        assert expected - submitted == timedelta(days=order["lead_time_days"])

    def test_order_listed_and_persisted(self, client, isolated_submitted_orders):
        """Test that a placed order appears in the list and is saved to disk."""
        order = self.place_order(client, [{"item_sku": "GSK-203", "quantity": 5}]).json()

        listed = client.get("/api/restock-orders").json()
        assert [o["id"] for o in listed] == [order["id"]]

        saved = json.loads(isolated_submitted_orders.read_text())
        assert saved[0]["order_number"] == order["order_number"]

    @pytest.mark.parametrize("items,budget", [
        ([], 1000),
        ([{"item_sku": "NOPE-000", "quantity": 1}], 1000),
        ([{"item_sku": "WDG-001", "quantity": 0}], 1000),
        ([{"item_sku": "WDG-001", "quantity": -3}], 1000),
        ([{"item_sku": "WDG-001", "quantity": 1}, {"item_sku": "WDG-001", "quantity": 2}], 1000),
        ([{"item_sku": "MTR-304", "quantity": 10}], 100),
    ])
    def test_invalid_orders_rejected(self, client, isolated_submitted_orders, items, budget):
        """Test that invalid orders return 400 and save nothing."""
        response = self.place_order(client, items, budget)
        assert response.status_code == 400
        assert "detail" in response.json()
        assert client.get("/api/restock-orders").json() == []
        assert not isolated_submitted_orders.exists()


class TestDemandRestockFields:
    """Test the restock fields added to demand forecasts."""

    def test_forecasts_have_cost_and_lead_time(self, client):
        """Test every forecast has a positive unit cost and lead time."""
        for forecast in client.get("/api/demand").json():
            assert forecast["unit_cost"] > 0
            assert forecast["lead_time_days"] > 0
