import pytest
from fastapi.testclient import TestClient
from decimal import Decimal

from app.main import app


class TestMenuItems:
    """Test suite for menu item endpoints."""
    
    def test_list_menu_items_empty(self, client, db_session):
        """Test listing menu items when database is empty."""
        response = client.get("/api/menu/items")
        assert response.status_code == 200
        assert response.json()["total"] == 0
        assert response.json()["count"] == 0
        assert response.json()["items"] == []
    
    def test_list_menu_items_with_data(self, client, sample_menu_items):
        """Test listing menu items with sample data."""
        response = client.get("/api/menu/items")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert data["count"] == 5
        assert len(data["items"]) == 5
    
    def test_list_menu_items_pagination(self, client, sample_menu_items):
        """Test pagination of menu items."""
        response = client.get("/api/menu/items?skip=0&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert data["count"] == 2
        assert len(data["items"]) == 2
    
    def test_list_menu_items_filter_available(self, client, sample_menu_items):
        """Test filtering menu items by availability."""
        response = client.get("/api/menu/items?available=true")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 4
        assert len(data["items"]) == 4
        for item in data["items"]:
            assert item["available"] is True
    
    def test_list_menu_items_filter_unavailable(self, client, sample_menu_items):
        """Test filtering unavailable menu items."""
        response = client.get("/api/menu/items?available=false")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1
        assert data["items"][0]["available"] is False
    
    def test_search_menu_items(self, client, sample_menu_items):
        """Test searching menu items."""
        response = client.get("/api/menu/items?search=chicken")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert "Grilled Chicken" in data["items"][0]["name"]
    
    def test_get_menu_item_by_id(self, client, sample_menu_items):
        """Test retrieving a specific menu item by ID."""
        item_id = sample_menu_items[0].id
        response = client.get(f"/api/menu/items/{item_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == item_id
        assert data["name"] == "Grilled Chicken"
    
    def test_get_menu_item_not_found(self, client):
        """Test retrieving non-existent menu item."""
        response = client.get("/api/menu/items/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]
    
    def test_create_menu_item(self, client):
        """Test creating a new menu item."""
        new_item = {
            "name": "New Pasta",
            "description": "Delicious new pasta dish",
            "price": 15.99,
            "available": True
        }
        response = client.post("/api/menu/items", json=new_item)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Pasta"
        assert data["price"] == 15.99
        assert data["available"] is True
        assert "id" in data
    
    def test_create_menu_item_duplicate_name(self, client, sample_menu_items):
        """Test creating menu item with duplicate name."""
        new_item = {
            "name": "Grilled Chicken",
            "description": "Another chicken dish",
            "price": 12.99,
            "available": True
        }
        response = client.post("/api/menu/items", json=new_item)
        assert response.status_code == 409
        assert "already exists" in response.json()["detail"]
    
    def test_update_menu_item(self, client, sample_menu_items):
        """Test updating a menu item."""
        item_id = sample_menu_items[0].id
        update_data = {
            "price": 13.99,
            "available": False
        }
        response = client.put(f"/api/menu/items/{item_id}", json=update_data)
        assert response.status_code == 200
        data = response.json()
        assert data["price"] == 13.99
        assert data["available"] is False
        assert data["name"] == "Grilled Chicken"  # Unchanged field
    
    def test_update_nonexistent_item(self, client):
        """Test updating non-existent item."""
        update_data = {"price": 10.00}
        response = client.put("/api/menu/items/999", json=update_data)
        assert response.status_code == 404
    
    def test_delete_menu_item(self, client, sample_menu_items):
        """Test deleting a menu item."""
        item_id = sample_menu_items[0].id
        response = client.delete(f"/api/menu/items/{item_id}")
        assert response.status_code == 204
        
        # Verify item is deleted
        response = client.get(f"/api/menu/items/{item_id}")
        assert response.status_code == 404
    
    def test_delete_nonexistent_item(self, client):
        """Test deleting non-existent item."""
        response = client.delete("/api/menu/items/999")
        assert response.status_code == 404
    
    def test_search_endpoint(self, client, sample_menu_items):
        """Test dedicated search endpoint."""
        response = client.get("/api/menu/search?query=salad")
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1
        assert "Salad" in data["items"][0]["name"]
    
    def test_available_items_endpoint(self, client, sample_menu_items):
        """Test getting only available items."""
        response = client.get("/api/menu/available")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 4
        for item in data["items"]:
            assert item["available"] is True


class TestMenuItemValidation:
    """Test validation of menu item data."""
    
    def test_create_item_missing_required_field(self, client):
        """Test creating item without required fields."""
        item = {"name": "Burger"}  # Missing price and other required fields
        response = client.post("/api/menu/items", json=item)
        assert response.status_code == 422  # Validation error
    
    def test_create_item_invalid_price(self, client):
        """Test creating item with invalid price."""
        item = {
            "name": "Invalid Item",
            "price": -5.00,  # Negative price
            "available": True
        }
        response = client.post("/api/menu/items", json=item)
        assert response.status_code == 422
    
    def test_create_item_zero_price(self, client):
        """Test creating item with zero price."""
        item = {
            "name": "Free Item",
            "price": 0.00,
            "available": True
        }
        response = client.post("/api/menu/items", json=item)
        assert response.status_code == 422  # Should not allow zero price
