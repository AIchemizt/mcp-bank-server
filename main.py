from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from typing import Optional
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./bank.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    balance = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    transactions = relationship("Transaction", back_populates="account")

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    type = Column(String, nullable=False)  # "deposit" or "withdrawal"
    amount = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
    account = relationship("Account", back_populates="transactions")

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic schemas
class AccountCreate(BaseModel):
    name: str
    email: str

class AccountResponse(BaseModel):
    id: int
    name: str
    email: str
    balance: float
    created_at: datetime

class TransactionRequest(BaseModel):
    amount: float

class TransactionResponse(BaseModel):
    id: int
    account_id: int
    type: str
    amount: float
    timestamp: datetime

class BalanceResponse(BaseModel):
    account_id: int
    name: str
    balance: float

# FastAPI app
app = FastAPI(title="MCP Bank Server", description="Simple banking API for ArmorIQ assignment")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "MCP Bank Server is running", "endpoints": ["/accounts", "/accounts/{id}/deposit", "/accounts/{id}/withdraw", "/accounts/{id}/balance", "/accounts/{id}/transactions"]}

# 1. Account Creation
@app.post("/accounts", response_model=AccountResponse)
def create_account(account: AccountCreate):
    db = SessionLocal()
    try:
        existing = db.query(Account).filter(Account.email == account.email).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")
        new_account = Account(name=account.name, email=account.email, balance=0.0)
        db.add(new_account)
        db.commit()
        db.refresh(new_account)
        return new_account
    finally:
        db.close()

# 2. Deposit
@app.post("/accounts/{account_id}/deposit", response_model=TransactionResponse)
def deposit(account_id: int, transaction: TransactionRequest):
    db = SessionLocal()
    try:
        account = db.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        if transaction.amount <= 0:
            raise HTTPException(status_code=400, detail="Amount must be positive")
        
        account.balance += transaction.amount
        new_transaction = Transaction(account_id=account_id, type="deposit", amount=transaction.amount)
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)
        return new_transaction
    finally:
        db.close()

# 3. Withdrawal
@app.post("/accounts/{account_id}/withdraw", response_model=TransactionResponse)
def withdraw(account_id: int, transaction: TransactionRequest):
    db = SessionLocal()
    try:
        account = db.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        if transaction.amount <= 0:
            raise HTTPException(status_code=400, detail="Amount must be positive")
        if account.balance < transaction.amount:
            raise HTTPException(status_code=400, detail="Insufficient balance")
        
        account.balance -= transaction.amount
        new_transaction = Transaction(account_id=account_id, type="withdrawal", amount=transaction.amount)
        db.add(new_transaction)
        db.commit()
        db.refresh(new_transaction)
        return new_transaction
    finally:
        db.close()

# 4. Balance Inquiry
@app.get("/accounts/{account_id}/balance", response_model=BalanceResponse)
def get_balance(account_id: int):
    db = SessionLocal()
    try:
        account = db.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        return {"account_id": account.id, "name": account.name, "balance": account.balance}
    finally:
        db.close()

# 5. Transaction History
@app.get("/accounts/{account_id}/transactions", response_model=list[TransactionResponse])
def get_transactions(account_id: int):
    db = SessionLocal()
    try:
        account = db.query(Account).filter(Account.id == account_id).first()
        if not account:
            raise HTTPException(status_code=404, detail="Account not found")
        transactions = db.query(Transaction).filter(Transaction.account_id == account_id).order_by(Transaction.timestamp.desc()).all()
        return transactions
    finally:
        db.close()
