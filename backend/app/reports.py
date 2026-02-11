from sqlalchemy.orm import Session
from sqlalchemy import func, cast, Numeric
from .models import InventoryItem

def inventory_report(db: Session):
    price = func.coalesce(InventoryItem.conservative_price_high_usd, 0)

    totals = db.query(
        func.count(InventoryItem.id),
        func.sum(price),
        func.sum(func.case((func.coalesce(InventoryItem.isbn_clean, "") == "", 1), else_=0))
    ).one()

    total_count = int(totals[0] or 0)
    total_value = float(totals[1] or 0)
    missing_isbn_count = int(totals[2] or 0)

    by_genre = db.query(
        InventoryItem.genre,
        func.count(InventoryItem.id).label("count"),
        func.sum(price).label("value")
    ).group_by(InventoryItem.genre).order_by(func.sum(price).desc()).all()

    by_binding = db.query(
        InventoryItem.binding,
        func.count(InventoryItem.id).label("count"),
        func.sum(price).label("value")
    ).group_by(InventoryItem.binding).order_by(func.sum(price).desc()).all()

    return {
        "total_count": total_count,
        "total_value": total_value,
        "missing_isbn_count": missing_isbn_count,
        "by_genre": [{"genre": g or "Unknown", "count": int(c), "value": float(v or 0)} for g, c, v in by_genre],
        "by_binding": [{"binding": b or "Unknown", "count": int(c), "value": float(v or 0)} for b, c, v in by_binding],
    }

def top_dollar_books(db: Session, limit: int = 50):
    q = db.query(InventoryItem).filter(InventoryItem.conservative_price_high_usd.isnot(None)) \
        .order_by(InventoryItem.conservative_price_high_usd.desc(), InventoryItem.title.asc()) \
        .limit(limit)
    items = q.all()
    return [{
        "id": it.id,
        "box": it.box,
        "box_sequence_id": it.box_sequence_id,
        "title": it.title,
        "authors": it.authors,
        "isbn_clean": it.isbn_clean,
        "genre": it.genre,
        "binding": it.binding,
        "price": float(it.conservative_price_high_usd or 0),
    } for it in items]

def summary_by_box(db: Session):
    price = func.coalesce(InventoryItem.conservative_price_high_usd, 0)

    rows = db.query(
        InventoryItem.box.label("box"),
        func.count(InventoryItem.id).label("book_count"),
        func.sum(price).label("value_sum"),
        func.avg(price).label("avg_value"),
        func.max(price).label("max_value"),
        func.sum(func.case((func.coalesce(InventoryItem.isbn_clean, "") == "", 1), else_=0)).label("missing_isbn_count"),
    ).group_by(InventoryItem.box).order_by(InventoryItem.box.asc()).all()

    return [{
        "box": r.box,
        "book_count": int(r.book_count or 0),
        "value_sum": float(r.value_sum or 0),
        "avg_value": float(r.avg_value or 0),
        "max_value": float(r.max_value or 0),
        "missing_isbn_count": int(r.missing_isbn_count or 0),
    } for r in rows]
