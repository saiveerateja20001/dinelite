from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal


class MenuItemBase(BaseModel):
    """Base schema for menu item with common fields."""
    name: str = Field(..., min_length=1, max_length=255, description="Menu item name")
    description: Optional[str] = Field(None, max_length=1000, description="Item description")
    price: Decimal = Field(..., gt=0, decimal_places=2, description="Item price")
    available: bool = Field(True, description="Whether item is available")


class MenuItemCreate(MenuItemBase):
    """Schema for creating a new menu item."""
    pass


class MenuItemUpdate(BaseModel):
    """Schema for updating a menu item."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    available: Optional[bool] = None


class MenuItemResponse(MenuItemBase):
    """Schema for menu item response."""
    id: int = Field(..., description="Menu item ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


class MenuListResponse(BaseModel):
    """Schema for menu list response."""
    items: list[MenuItemResponse]
    total: int = Field(..., description="Total number of items")
    count: int = Field(..., description="Number of items in this response")


class HealthResponse(BaseModel):
    """Schema for health check response."""
    status: str = Field(..., description="Service status (healthy/unhealthy)")
    service: str = Field("menu-service", description="Service name")
    version: str = Field("1.0.0", description="Service version")
    timestamp: datetime = Field(..., description="Response timestamp")
