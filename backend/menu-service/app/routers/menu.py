from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from decimal import Decimal
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/menu", tags=["menu"])


@router.get("/items", response_model=schemas.MenuListResponse, summary="List all menu items")
def list_menu_items(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Maximum items to return"),
    available: bool = Query(None, description="Filter by availability"),
    search: str = Query(None, description="Search by name or description"),
    db: Session = Depends(get_db)
):
    """
    Retrieve all menu items with optional filtering and search.
    
    Query parameters:
    - skip: Pagination offset (default: 0)
    - limit: Maximum items to return (default: 10, max: 100)
    - available: Filter by availability (true/false)
    - search: Search term for name/description
    """
    query = db.query(models.MenuItem)
    
    # Apply availability filter
    if available is not None:
        query = query.filter(models.MenuItem.available == available)
    
    # Apply search filter
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            models.MenuItem.name.ilike(search_term) | 
            models.MenuItem.description.ilike(search_term)
        )
    
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    
    return schemas.MenuListResponse(
        items=items,
        total=total,
        count=len(items)
    )


@router.get("/items/{item_id}", response_model=schemas.MenuItemResponse, summary="Get menu item by ID")
def get_menu_item(item_id: int, db: Session = Depends(get_db)):
    """Retrieve a specific menu item by ID."""
    item = db.query(models.MenuItem).filter(models.MenuItem.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=404,
            detail=f"Menu item with ID {item_id} not found"
        )
    return item


@router.post("/items", response_model=schemas.MenuItemResponse, status_code=201, summary="Create new menu item")
def create_menu_item(
    item: schemas.MenuItemCreate,
    db: Session = Depends(get_db)
):
    """Create a new menu item."""
    # Check if item with same name exists
    existing = db.query(models.MenuItem).filter(
        models.MenuItem.name == item.name
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Menu item with name '{item.name}' already exists"
        )
    
    db_item = models.MenuItem(
        name=item.name,
        description=item.description,
        price=item.price,
        available=item.available
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.put("/items/{item_id}", response_model=schemas.MenuItemResponse, summary="Update menu item")
def update_menu_item(
    item_id: int,
    item_update: schemas.MenuItemUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing menu item."""
    db_item = db.query(models.MenuItem).filter(models.MenuItem.id == item_id).first()
    
    if not db_item:
        raise HTTPException(
            status_code=404,
            detail=f"Menu item with ID {item_id} not found"
        )
    
    # Check if new name conflicts with existing items
    if item_update.name and item_update.name != db_item.name:
        existing = db.query(models.MenuItem).filter(
            models.MenuItem.name == item_update.name
        ).first()
        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"Menu item with name '{item_update.name}' already exists"
            )
    
    update_data = item_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


@router.delete("/items/{item_id}", status_code=204, summary="Delete menu item")
def delete_menu_item(item_id: int, db: Session = Depends(get_db)):
    """Delete a menu item."""
    db_item = db.query(models.MenuItem).filter(models.MenuItem.id == item_id).first()
    
    if not db_item:
        raise HTTPException(
            status_code=404,
            detail=f"Menu item with ID {item_id} not found"
        )
    
    db.delete(db_item)
    db.commit()
    return None


@router.get("/search", response_model=schemas.MenuListResponse, summary="Search menu items")
def search_menu_items(
    query: str = Query(..., min_length=1, description="Search query"),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Search menu items by name or description."""
    search_term = f"%{query}%"
    items_query = db.query(models.MenuItem).filter(
        models.MenuItem.name.ilike(search_term) | 
        models.MenuItem.description.ilike(search_term)
    )
    
    total = items_query.count()
    items = items_query.offset(skip).limit(limit).all()
    
    return schemas.MenuListResponse(
        items=items,
        total=total,
        count=len(items)
    )


@router.get("/available", response_model=schemas.MenuListResponse, summary="Get available items")
def get_available_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get only available menu items."""
    query = db.query(models.MenuItem).filter(models.MenuItem.available == True)
    total = query.count()
    items = query.offset(skip).limit(limit).all()
    
    return schemas.MenuListResponse(
        items=items,
        total=total,
        count=len(items)
    )
