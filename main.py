from datetime import datetime
from typing import List

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import Transaction
from .schemas import AnalyticsResponse, TransactionCreate, TransactionResponse, TransactionUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Finance Tracker API",
    description="REST API for the Week 8 Full-Stack Python Capstone.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "Smart Finance Tracker API is running", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.post("/transactions", response_model=TransactionResponse, status_code=201)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    item = Transaction(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@app.get("/transactions", response_model=List[TransactionResponse])
def list_transactions(
    transaction_type: str | None = Query(default=None),
    category: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Transaction)
    if transaction_type:
        transaction_type = transaction_type.lower()
        if transaction_type not in {"income", "expense"}:
            raise HTTPException(status_code=400, detail="Invalid transaction type.")
        query = query.filter(Transaction.transaction_type == transaction_type)
    if category:
        query = query.filter(Transaction.category == category)
    return query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()

@app.get("/transactions/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    item = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    return item

@app.put("/transactions/{transaction_id}", response_model=TransactionResponse)
def update_transaction(transaction_id: int, payload: TransactionUpdate, db: Session = Depends(get_db)):
    item = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    for key, value in payload.model_dump().items():
        setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return item

@app.delete("/transactions/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    item = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Transaction not found.")
    db.delete(item)
    db.commit()
    return {"message": "Transaction deleted successfully."}

@app.get("/analytics", response_model=AnalyticsResponse)
def analytics(db: Session = Depends(get_db)):
    income = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.transaction_type == "income"
    ).scalar()
    expense = db.query(func.coalesce(func.sum(Transaction.amount), 0)).filter(
        Transaction.transaction_type == "expense"
    ).scalar()
    count = db.query(func.count(Transaction.id)).scalar() or 0
    income, expense = float(income or 0), float(expense or 0)
    return {
        "total_income": income,
        "total_expense": expense,
        "balance": income - expense,
        "transaction_count": count,
    }

@app.get("/analytics/by-category")
def analytics_by_category(
    transaction_type: str = Query(default="expense"),
    db: Session = Depends(get_db),
):
    transaction_type = transaction_type.lower()
    if transaction_type not in {"income", "expense"}:
        raise HTTPException(status_code=400, detail="Invalid transaction type.")
    rows = (
        db.query(Transaction.category, func.sum(Transaction.amount).label("total"))
        .filter(Transaction.transaction_type == transaction_type)
        .group_by(Transaction.category)
        .order_by(func.sum(Transaction.amount).desc())
        .all()
    )
    return [{"category": category, "total": float(total)} for category, total in rows]
