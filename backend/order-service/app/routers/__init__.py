from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from decimal import Decimal
from datetime import datetime
import uuid

from app.database import get_db
from app import models, schemas
from app.services import MenuServiceClient

router = APIRouter(prefix="/api/orders", tags=["orders"])
menu_client = MenuServiceClient()


def generate_order_id() -> str:
    """Generate a unique order ID."""
    return f"ORD-{uuid.uuid4().hex[:8].upper()}"


@router.get("/", response_model=schemas.OrderListResponse, summary="List all orders")
def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: str = Query(None),
    customer_name: str = Query(None),
    db: Session = Depends(get_db)
):
    """
    Retrieve all orders with optional filtering.
    
    Query parameters:
    - skip: Pagination offset (default: 0)
    - limit: Maximum orders to return (default: 10, max: 100)
    - status: Filter by order status (pending, confirmed, processing, completed, cancelled)
    - customer_name: Filter by customer name (partial match)
    """
    query = db.query(models.Order)
    
    if status:
        query = query.filter(models.Order.status == status)
    
    if customer_name:
        search_term = f"%{customer_name}%"
        query = query.filter(models.Order.customer_name.ilike(search_term))
    
    total = query.count()
    orders = query.order_by(desc(models.Order.created_at)).offset(skip).limit(limit).all()
    
    return schemas.OrderListResponse(
        orders=orders,
        total=total,
        count=len(orders)
    )


@router.get("/{order_id}", response_model=schemas.OrderResponse, summary="Get order by ID")
def get_order(order_id: str, db: Session = Depends(get_db)):
    """Retrieve a specific order by order ID."""
    order = db.query(models.Order).filter(models.Order.order_id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    # Load order items
    items = db.query(models.OrderItem).filter(
        models.OrderItem.order_id == order.id
    ).all()
    
    return schemas.OrderResponse(
        id=order.id,
        order_id=order.order_id,
        customer_name=order.customer_name,
        status=order.status,
        total_price=order.total_price,
        items=items,
        created_at=order.created_at,
        updated_at=order.updated_at
    )


@router.post("/", response_model=schemas.OrderResponse, status_code=201, summary="Create new order")
def create_order(
    order: schemas.OrderCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new order.
    
    Validates that all menu items exist and are available before creating the order.
    """
    # Validate menu items exist and are available
    item_ids = [item.menu_item_id for item in order.items]
    valid, invalid_ids = menu_client.validate_menu_items(item_ids)
    
    if not valid:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid or unavailable menu items: {invalid_ids}"
        )
    
    # Calculate total price
    total_price = sum(
        Decimal(str(item.quantity)) * item.price_at_order 
        for item in order.items
    )
    
    # Create order
    db_order = models.Order(
        order_id=generate_order_id(),
        customer_name=order.customer_name,
        status="pending",
        total_price=total_price
    )
    
    db.add(db_order)
    db.flush()  # Get the order ID
    
    # Create order items
    order_items = []
    for item in order.items:
        db_item = models.OrderItem(
            order_id=db_order.id,
            menu_item_id=item.menu_item_id,
            menu_item_name=item.menu_item_name,
            quantity=item.quantity,
            price_at_order=item.price_at_order
        )
        db.add(db_item)
        order_items.append(db_item)
    
    db.commit()
    db.refresh(db_order)
    
    return schemas.OrderResponse(
        id=db_order.id,
        order_id=db_order.order_id,
        customer_name=db_order.customer_name,
        status=db_order.status,
        total_price=db_order.total_price,
        items=order_items,
        created_at=db_order.created_at,
        updated_at=db_order.updated_at
    )


@router.put("/{order_id}", response_model=schemas.OrderResponse, summary="Update order")
def update_order(
    order_id: str,
    order_update: schemas.OrderUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing order."""
    db_order = db.query(models.Order).filter(models.Order.order_id == order_id).first()
    
    if not db_order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    # Validate status transition
    valid_statuses = ["pending", "confirmed", "processing", "completed", "cancelled"]
    if order_update.status and order_update.status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Valid statuses: {valid_statuses}"
        )
    
    if order_update.status:
        db_order.status = order_update.status
    
    if order_update.customer_name:
        db_order.customer_name = order_update.customer_name
    
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    
    # Load order items
    items = db.query(models.OrderItem).filter(
        models.OrderItem.order_id == db_order.id
    ).all()
    
    return schemas.OrderResponse(
        id=db_order.id,
        order_id=db_order.order_id,
        customer_name=db_order.customer_name,
        status=db_order.status,
        total_price=db_order.total_price,
        items=items,
        created_at=db_order.created_at,
        updated_at=db_order.updated_at
    )


@router.delete("/{order_id}", status_code=204, summary="Cancel order")
def cancel_order(order_id: str, db: Session = Depends(get_db)):
    """Cancel an order by changing its status to 'cancelled'."""
    db_order = db.query(models.Order).filter(models.Order.order_id == order_id).first()
    
    if not db_order:
        raise HTTPException(
            status_code=404,
            detail=f"Order {order_id} not found"
        )
    
    if db_order.status == "completed":
        raise HTTPException(
            status_code=400,
            detail="Cannot cancel completed order"
        )
    
    db_order.status = "cancelled"
    db.add(db_order)
    db.commit()
    
    return None


@router.get("/customer/{customer_name}", response_model=schemas.OrderListResponse, summary="Get orders by customer")
def get_customer_orders(
    customer_name: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all orders for a specific customer."""
    query = db.query(models.Order).filter(
        models.Order.customer_name.ilike(f"%{customer_name}%")
    )
    
    total = query.count()
    orders = query.order_by(desc(models.Order.created_at)).offset(skip).limit(limit).all()
    
    return schemas.OrderListResponse(
        orders=orders,
        total=total,
        count=len(orders)
    )


@router.get("/status/{status}", response_model=schemas.OrderListResponse, summary="Get orders by status")
def get_orders_by_status(
    status: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get all orders with a specific status."""
    valid_statuses = ["pending", "confirmed", "processing", "completed", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Valid statuses: {valid_statuses}"
        )
    
    query = db.query(models.Order).filter(models.Order.status == status)
    total = query.count()
    orders = query.order_by(desc(models.Order.created_at)).offset(skip).limit(limit).all()
    
    return schemas.OrderListResponse(
        orders=orders,
        total=total,
        count=len(orders)
    )
