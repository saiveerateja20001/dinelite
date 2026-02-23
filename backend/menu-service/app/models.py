from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean, DateTime, func
from datetime import datetime
from app.database import Base


class MenuItem(Base):
    """Menu item model representing a restaurant menu item."""
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)
    available = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<MenuItem(id={self.id}, name='{self.name}', price={self.price}, available={self.available})>"
