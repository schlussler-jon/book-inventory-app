from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .db import get_db
from .auth import verify_google_id_token
from .reports import inventory_report, top_dollar_books, summary_by_box

app = FastAPI(title="Paperback Inventory")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/auth/google")
def auth_google(payload: dict):
    # frontend sends: {"id_token": "..."}
    info = verify_google_id_token(payload["id_token"])
    # V1: return verified identity; V1.1: issue JWT
    return {"email": info["email"], "name": info["name"]}

@app.get("/reports/inventory")
def get_inventory_report(db: Session = Depends(get_db)):
    return inventory_report(db)

@app.get("/reports/top-dollar")
def get_top_dollar(limit: int = 50, db: Session = Depends(get_db)):
    return top_dollar_books(db, limit=limit)

@app.get("/reports/by-box")
def get_by_box(db: Session = Depends(get_db)):
    return summary_by_box(db)
