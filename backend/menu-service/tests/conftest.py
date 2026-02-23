import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session
from fastapi.testclient import TestClient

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
def sample_menu_items(db_session):
    """Create sample menu items for testing."""
    items = [
        models.MenuItem(
            name="Grilled Chicken",
            description="Delicious grilled chicken with herbs",
            price=12.99,
            available=True
        ),
        models.MenuItem(
            name="Caesar Salad",
            description="Fresh caesar salad with croutons",
            price=8.50,
            available=True
        ),
        models.MenuItem(
            name="Pasta Carbonara",
            description="Classic Italian pasta with bacon and cream",
            price=14.99,
            available=False
        ),
        models.MenuItem(
            name="Burger",
            description="Juicy burger with lettuce, tomato, and cheese",
            price=10.99,
            available=True
        ),
        models.MenuItem(
            name="Fish and Chips",
            description="Crispy fish with golden chips",
            price=13.50,
            available=True
        ),
    ]
    
    for item in items:
        db_session.add(item)
    
    db_session.commit()
    
    for item in items:
        db_session.refresh(item)
    
    return items
