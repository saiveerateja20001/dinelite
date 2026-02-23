import pytest
from unittest.mock import patch


class TestHealthCheck:
    """Test suite for health check endpoints."""
    
    def test_health_check_endpoint(self, client):
        """Test health check endpoint returns 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "order-service"
        assert data["version"] == "1.0.0"
        assert "timestamp" in data
    
    def test_metrics_endpoint(self, client):
        """Test metrics endpoint returns Prometheus format."""
        response = client.get("/metrics")
        assert response.status_code == 200
        
        content = response.text
        assert "order_service_up" in content
        assert "order_service_info" in content
        assert "1.0.0" in content
        assert response.headers["content-type"] == "text/plain; charset=utf-8"
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns service information."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert data["service"] == "order-service"
        assert data["version"] == "1.0.0"
        assert "docs_url" in data
        assert "health_url" in data
