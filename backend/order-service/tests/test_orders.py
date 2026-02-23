import pytest
from decimal import Decimal


class TestOrderEndpoints:
    """Test suite for order endpoints."""
    
    def test_list_orders_empty(self, client):
        """Test listing orders when database is empty."""
        response = client.get("/api/orders/")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0
        assert data["count"] == 0
        assert data["orders"] == []
    
    def test_list_orders_with_data(self, client, sample_orders):
        """Test listing orders with sample data."""
        response = client.get("/api/orders/")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert data["count"] == 2
    
    def test_list_orders_pagination(self, client, sample_orders):
        """Test pagination of orders."""
        response = client.get("/api/orders/?skip=0&limit=1")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert data["count"] == 1
    
    def test_list_orders_filter_by_status(self, client, sample_orders):
        """Test filtering orders by status."""
        response = client.get("/api/orders/?status=pending")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["orders"][0]["status"] == "pending"
    
    def test_list_orders_filter_by_customer(self, client, sample_orders):
        """Test filtering orders by customer name."""
        response = client.get("/api/orders/?customer_name=John")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert "John" in data["orders"][0]["customer_name"]
    
    def test_get_order_by_id(self, client, sample_orders):
        """Test retrieving a specific order."""
        order_id = sample_orders[0].order_id
        response = client.get(f"/api/orders/{order_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["order_id"] == order_id
        assert data["customer_name"] == "John Doe"
        assert len(data["items"]) == 1
    
    def test_get_order_not_found(self, client):
        """Test retrieving non-existent order."""
        response = client.get("/api/orders/ORD-NOTFOUND")
        assert response.status_code == 404
    
    def test_create_order(self, client, mock_menu_service):
        """Test creating a new order."""
        new_order = {
            "customer_name": "New Customer",
            "items": [
                {
                    "menu_item_id": 1,
                    "menu_item_name": "Burger",
                    "quantity": 2,
                    "price_at_order": 10.99
                }
            ]
        }
        response = client.post("/api/orders/", json=new_order)
        assert response.status_code == 201
        data = response.json()
        assert data["order_id"].startswith("ORD-")
        assert data["customer_name"] == "New Customer"
        assert data["status"] == "pending"
        assert data["total_price"] == 21.98
        assert len(data["items"]) == 1
    
    def test_create_order_multiple_items(self, client, mock_menu_service):
        """Test creating order with multiple items."""
        new_order = {
            "customer_name": "Test Customer",
            "items": [
                {
                    "menu_item_id": 1,
                    "menu_item_name": "Burger",
                    "quantity": 2,
                    "price_at_order": 10.99
                },
                {
                    "menu_item_id": 2,
                    "menu_item_name": "Pizza",
                    "quantity": 1,
                    "price_at_order": 12.99
                }
            ]
        }
        response = client.post("/api/orders/", json=new_order)
        assert response.status_code == 201
        data = response.json()
        assert len(data["items"]) == 2
        assert data["total_price"] == 34.97  # (2 * 10.99) + 12.99
    
    def test_create_order_invalid_menu_item(self, client):
        """Test creating order with invalid menu item."""
        new_order = {
            "customer_name": "Test Customer",
            "items": [
                {
                    "menu_item_id": 999,
                    "menu_item_name": "Unknown Item",
                    "quantity": 1,
                    "price_at_order": 10.00
                }
            ]
        }
        
        with patch('app.routers.menu_client.validate_menu_items', return_value=(False, [999])):
            response = client.post("/api/orders/", json=new_order)
            assert response.status_code == 400
            assert "Invalid" in response.json()["detail"]
    
    def test_update_order_status(self, client, sample_orders):
        """Test updating order status."""
        order_id = sample_orders[0].order_id
        update_data = {"status": "confirmed"}
        response = client.put(f"/api/orders/{order_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "confirmed"
    
    def test_update_order_invalid_status(self, client, sample_orders):
        """Test updating with invalid status."""
        order_id = sample_orders[0].order_id
        update_data = {"status": "invalid_status"}
        response = client.put(f"/api/orders/{order_id}", json=update_data)
        assert response.status_code == 400
    
    def test_cancel_order(self, client, sample_orders):
        """Test cancelling an order."""
        order_id = sample_orders[0].order_id  # pending order
        response = client.delete(f"/api/orders/{order_id}")
        assert response.status_code == 204
        
        # Verify order is cancelled
        response = client.get(f"/api/orders/{order_id}")
        assert response.status_code == 200
        assert response.json()["status"] == "cancelled"
    
    def test_cancel_completed_order(self, client, sample_orders):
        """Test cannot cancel completed order."""
        order_id = sample_orders[1].order_id  # completed order
        response = client.delete(f"/api/orders/{order_id}")
        assert response.status_code == 400
        assert "completed" in response.json()["detail"]
    
    def test_customer_orders_endpoint(self, client, sample_orders):
        """Test getting orders for a specific customer."""
        response = client.get("/api/orders/customer/John")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert "John" in data["orders"][0]["customer_name"]
    
    def test_orders_by_status_endpoint(self, client, sample_orders):
        """Test getting orders by status."""
        response = client.get("/api/orders/status/completed")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert data["orders"][0]["status"] == "completed"
    
    def test_orders_by_status_invalid(self, client):
        """Test invalid status filter."""
        response = client.get("/api/orders/status/invalid")
        assert response.status_code == 400


class TestOrderValidation:
    """Test validation of order data."""
    
    def test_create_order_missing_customer(self, client):
        """Test creating order without customer name."""
        new_order = {
            "items": [
                {
                    "menu_item_id": 1,
                    "menu_item_name": "Burger",
                    "quantity": 1,
                    "price_at_order": 10.99
                }
            ]
        }
        response = client.post("/api/orders/", json=new_order)
        assert response.status_code == 422
    
    def test_create_order_no_items(self, client):
        """Test creating order without items."""
        new_order = {
            "customer_name": "Test Customer",
            "items": []
        }
        response = client.post("/api/orders/", json=new_order)
        assert response.status_code == 422
    
    def test_create_order_invalid_quantity(self, client):
        """Test creating order with invalid quantity."""
        new_order = {
            "customer_name": "Test Customer",
            "items": [
                {
                    "menu_item_id": 1,
                    "menu_item_name": "Burger",
                    "quantity": 0,  # Invalid
                    "price_at_order": 10.99
                }
            ]
        }
        response = client.post("/api/orders/", json=new_order)
        assert response.status_code == 422
