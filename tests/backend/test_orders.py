"""
Tests for orders API endpoints.
"""
import pytest


VALID_STATUSES = ["delivered", "shipped", "processing", "backordered"]


class TestOrdersEndpoints:
    """Test suite for order-related endpoints."""

    def test_get_all_orders(self, client):
        """Test getting all orders."""
        response = client.get("/api/orders")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        first_order = data[0]
        for field in [
            "id", "order_number", "customer", "items", "status",
            "order_date", "expected_delivery", "total_value",
            "warehouse", "category",
        ]:
            assert field in first_order

    def test_get_orders_with_all_filters_returns_everything(self, client):
        """Test that 'all' on every filter is the same as no filter."""
        unfiltered = client.get("/api/orders").json()
        response = client.get(
            "/api/orders?warehouse=all&category=all&status=all&month=all"
        )
        assert response.status_code == 200
        assert len(response.json()) == len(unfiltered)

    def test_get_orders_by_warehouse(self, client):
        """Test filtering orders by warehouse."""
        response = client.get("/api/orders?warehouse=Tokyo")
        assert response.status_code == 200

        data = response.json()
        assert len(data) > 0
        for order in data:
            assert order["warehouse"] == "Tokyo"

    def test_get_orders_by_category(self, client):
        """Test filtering orders by category, case-insensitively."""
        response = client.get("/api/orders?category=power supplies")
        assert response.status_code == 200

        data = response.json()
        assert len(data) > 0
        for order in data:
            assert order["category"].lower() == "power supplies"

    def test_get_orders_by_status(self, client):
        """Test filtering orders by status, case-insensitively."""
        response = client.get("/api/orders?status=delivered")
        assert response.status_code == 200

        data = response.json()
        assert len(data) > 0
        for order in data:
            assert order["status"].lower() == "delivered"

    def test_get_orders_by_month(self, client):
        """Test filtering orders by a single month."""
        response = client.get("/api/orders?month=2025-03")
        assert response.status_code == 200

        data = response.json()
        assert len(data) > 0
        for order in data:
            assert order["order_date"].startswith("2025-03")

    def test_get_orders_by_quarter(self, client):
        """Test filtering orders by quarter."""
        response = client.get("/api/orders?month=Q3-2025")
        assert response.status_code == 200

        data = response.json()
        assert len(data) > 0
        for order in data:
            assert order["order_date"][:7] in ["2025-07", "2025-08", "2025-09"]

    def test_quarter_matches_sum_of_its_months(self, client):
        """Test that a quarter returns exactly the orders of its three months."""
        quarter = client.get("/api/orders?month=Q2-2025").json()
        by_month = sum(
            len(client.get(f"/api/orders?month={m}").json())
            for m in ["2025-04", "2025-05", "2025-06"]
        )
        assert len(quarter) == by_month

    def test_get_orders_multiple_filters(self, client):
        """Test filtering orders with several filters at once."""
        response = client.get(
            "/api/orders?warehouse=San Francisco&status=Delivered&month=Q1-2025"
        )
        assert response.status_code == 200

        data = response.json()
        for order in data:
            assert order["warehouse"] == "San Francisco"
            assert order["status"].lower() == "delivered"
            assert order["order_date"][:7] in ["2025-01", "2025-02", "2025-03"]

    def test_get_orders_unknown_warehouse_returns_empty(self, client):
        """Test that a warehouse with no orders returns an empty list."""
        response = client.get("/api/orders?warehouse=Nowhere")
        assert response.status_code == 200
        assert response.json() == []

    def test_get_order_by_id(self, client):
        """Test getting a specific order by ID."""
        all_orders = client.get("/api/orders").json()
        order_id = all_orders[0]["id"]

        response = client.get(f"/api/orders/{order_id}")
        assert response.status_code == 200

        order = response.json()
        assert order["id"] == order_id
        assert order["order_number"] == all_orders[0]["order_number"]

    def test_get_nonexistent_order(self, client):
        """Test getting an order that doesn't exist."""
        response = client.get("/api/orders/nonexistent-order-999")
        assert response.status_code == 404

        data = response.json()
        assert "detail" in data
        assert "not found" in data["detail"].lower()

    def test_order_items_structure(self, client):
        """Test that order items have the expected fields and types."""
        data = client.get("/api/orders").json()

        for order in data:
            assert isinstance(order["items"], list)
            assert len(order["items"]) > 0
            for item in order["items"]:
                assert "sku" in item
                assert "name" in item
                assert isinstance(item["quantity"], int)
                assert isinstance(item["unit_price"], (int, float))
                assert item["quantity"] > 0
                assert item["unit_price"] >= 0

    def test_order_status_values(self, client):
        """Test that every order has a known status."""
        data = client.get("/api/orders").json()

        for order in data:
            assert order["status"].lower() in VALID_STATUSES

    def test_order_dates_format(self, client):
        """Test that order dates are ISO datetimes and delivery is not before ordering."""
        data = client.get("/api/orders").json()

        for order in data:
            assert order["order_date"].startswith("2025-")
            assert "T" in order["order_date"]
            assert "T" in order["expected_delivery"]
            assert order["expected_delivery"] >= order["order_date"]

    def test_order_total_value_calculation(self, client):
        """Test that each order's total equals the sum of its line items."""
        data = client.get("/api/orders").json()

        for order in data:
            assert order["total_value"] > 0
            calculated_total = sum(
                item["quantity"] * item["unit_price"] for item in order["items"]
            )
            assert abs(order["total_value"] - calculated_total) < 0.01
