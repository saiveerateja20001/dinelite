import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.database import Base, get_db
from app.main import app
from app import models


# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"


@pytest.fixture(scope="function")
def db_engine():
    """Create test database engine."""
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=None
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Cleanup
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create test database session."""
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    
    db = TestingSessionLocal()
    yield db
    db.close()


@pytest.fixture(scope="function")
def client(db_session):
    """Create test client with overridden database dependency."""
    def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def mock_menu_service():
    """Mock menu service client."""
    with patch('app.routers.menu_client') as mock:
        mock.validate_menu_items.return_value = (True, [])
        mock.get_menu_item.return_value = {
            "id": 1,
            "name": "Burger",
            "price": 10.99,
            "available": True
        }
        mock.get_menu_items.return_value = {
            1: {"id": 1, "name": "Burger", "price": 10.99, "available": True},
            2: {"id": 2, "name": "Pizza", "price": 12.99, "available": True},
        }
        mock.health_check.return_value = True
        yield mock


@pytest.fixture(scope="function")
def sample_orders(db_session):
    """Create sample orders for testing."""
    # Create orders
    order1 = models.Order(
        order_id="ORD-12345678",
        customer_name="John Doe",
        status="pending",
        total_price=21.98
    )
    
    order2 = models.Order(
        order_id="ORD-87654321",
        customer_name="Jane Smith",
        status="completed",
        total_price=32.97
    )
    
    db_session.add(order1)
    db_session.add(order2)
    db_session.flush()
    
    # Create order items
    item1 = models.OrderItem(
        order_id=order1.id,
        menu_item_id=1,
        menu_item_name="Burger",
        quantity=2,
        price_at_order=10.99
    )
    
    item2 = models.OrderItem(
        order_id=order2.id,
        menu_item_id=2,
        menu_item_name="Pizza",
        quantity=3,
        price_at_order=10.99
    )
    
    db_session.add(item1)
    db_session.add(item2)
    db_session.commit()
    
    return [order1, order2]
