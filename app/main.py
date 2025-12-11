from datetime import datetime
import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import categorize
from app.config import settings
from app.dao import store
from app.fraud.engine import compute_scores
from app.models import (
    EnrichResponse,
    FraudCheckResponse,
    Merchant,
    Transaction,
    TransactionInitiateRequest,
    TransactionResponse,
)
from app.places_client import fetch_merchant


app = FastAPI(title="Smart Transaction Categorization & Fraud Detection (POC)")

frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/", include_in_schema=False)
async def root():
    index_path = frontend_dir / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Frontend not found. Ensure frontend/index.html exists."}


def get_profile_or_404(profile_id: str):
    profile = store.get_profile(profile_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


def get_account_or_404(account_id: str):
    acct = store.get_account(account_id)
    if not acct:
        raise HTTPException(status_code=404, detail="Account not found")
    return acct


@app.post("/transaction/initiate", response_model=TransactionResponse)
async def initiate(req: TransactionInitiateRequest):
    get_account_or_404(req.account_id)
    profile = get_profile_or_404(req.profile_id)

    merchant: Merchant = await fetch_merchant(req.merchant_name)
    category = categorize.category_for_mcc(merchant.mcc)
    fraud = compute_scores(profile, merchant, req.amount, req.timestamp)

    txn = Transaction(
        id=str(uuid.uuid4()),
        account_id=req.account_id,
        profile_id=req.profile_id,
        timestamp=req.timestamp,
        amount=req.amount,
        merchant=merchant,
        category=category,
        fraud=fraud,
    )
    store.add_transaction(txn)
    return TransactionResponse(transaction=txn)


@app.post("/transaction/enrich", response_model=EnrichResponse)
async def enrich(merchant_name: str):
    merchant = await fetch_merchant(merchant_name)
    category = categorize.category_for_mcc(merchant.mcc)
    return EnrichResponse(merchant=merchant, category=category)


@app.post("/fraud/check", response_model=FraudCheckResponse)
async def fraud_check(profile_id: str, merchant_name: str, amount: float, timestamp: datetime):
    profile = get_profile_or_404(profile_id)
    merchant = await fetch_merchant(merchant_name)
    fraud = compute_scores(profile, merchant, amount, timestamp)
    return FraudCheckResponse(fraud=fraud)


@app.get("/transactions/recent", response_model=list[Transaction])
async def recent_transactions(limit: int = 20):
    return store.recent_transactions(limit)

