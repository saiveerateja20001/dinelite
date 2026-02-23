from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, func
from datetime import datetime
from app.database import Base


class Order(Base):
    """Order model representing a customer order."""
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(String(20), nullable=False, unique=True, index=True)
    customer_name = Column(String(255), nullable=False, index=True)
    status = Column(String(20), default="pending", index=True)  # pending, confirmed, processing, completed, cancelled
    total_price = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<Order(order_id={self.order_id}, customer={self.customer_name}, status={self.status}, total={self.total_price})>"


class OrderItem(Base):
    """OrderItem model representing items in an order."""
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    menu_item_id = Column(Integer, nullable=False, index=True)
    menu_item_name = Column(String(255), nullable=False)  # Denormalized for convenience
    quantity = Column(Integer, nullable=False)
    price_at_order = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    def __repr__(self):
        return f"<OrderItem(order_id={self.order_id}, menu_item_id={self.menu_item_id}, quantity={self.quantity})>"
