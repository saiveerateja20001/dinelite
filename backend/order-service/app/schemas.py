from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


class OrderItemCreate(BaseModel):
    """Schema for creating an order item."""
    menu_item_id: int = Field(..., description="Menu item ID")
    menu_item_name: str = Field(..., description="Menu item name")
    quantity: int = Field(..., gt=0, description="Quantity of items")
    price_at_order: Decimal = Field(..., gt=0, decimal_places=2, description="Price per item at order time")


class OrderItemResponse(BaseModel):
    """Schema for order item response."""
    id: int
    menu_item_id: int
    menu_item_name: str
    quantity: int
    price_at_order: Decimal

    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    """Schema for creating a new order."""
    customer_name: str = Field(..., min_length=1, max_length=255, description="Customer name")
    items: list[OrderItemCreate] = Field(..., min_items=1, description="Order items")

    class Config:
        from_attributes = True


class OrderUpdate(BaseModel):
    """Schema for updating an order."""
    status: Optional[str] = Field(None, description="Order status")
    customer_name: Optional[str] = None


class OrderResponse(BaseModel):
    """Schema for order response."""
    id: int = Field(..., description="Order ID")
    order_id: str = Field(..., description="Order number")
    customer_name: str
    status: str
    total_price: Decimal
    items: list[OrderItemResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    """Schema for order list response."""
    orders: list[OrderResponse]
    total: int = Field(..., description="Total number of orders")
    count: int = Field(..., description="Number of orders in this response")


class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str = Field(..., description="Service status")
    service: str = Field("order-service", description="Service name")
    version: str = Field("1.0.0", description="Service version")
    timestamp: datetime = Field(..., description="Response timestamp")


class MenuItemResponse(BaseModel):
    """Schema for menu item from menu-service."""
    id: int
    name: str
    price: Decimal
    available: bool


class OrderValidationError(BaseModel):
    """Schema for order validation error."""
    detail: str
    invalid_items: Optional[list[int]] = None  # menu_item_ids that are invalid
