import uuid
from sqlalchemy import Column, String, Integer, Numeric, DateTime, func, Index
from .db import Base

class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    box = Column(Integer, index=True, nullable=True)
    box_sequence_id = Column(String, unique=True, index=True, nullable=False)

    title = Column(String, index=True, nullable=False)
    authors = Column(String, nullable=True)

    isbn_raw = Column(String, nullable=True)
    isbn_clean = Column(String, index=True, nullable=True)

    publisher = Column(String, nullable=True)
    copyright_year = Column(Integer, nullable=True)

    binding = Column(String, nullable=True)
    genre = Column(String, index=True, nullable=True)

    conservative_price_high_usd = Column(Numeric(10, 2), index=True, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

Index("idx_items_box_price", InventoryItem.box, InventoryItem.conservative_price_high_usd)
