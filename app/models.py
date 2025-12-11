from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class GeoPoint(BaseModel):
    lat: float
    lng: float


class Merchant(BaseModel):
    name: str
    mcc: str
    industry: Optional[str] = None
    location: Optional[GeoPoint] = None


class FraudScores(BaseModel):
    sender_score: float = 0
    receiver_score: float = 0
    final_score: float = 0
    is_fraud: bool = False
    reasons: List[str] = Field(default_factory=list)


class Transaction(BaseModel):
    id: str
    account_id: str
    profile_id: str
    timestamp: datetime
    amount: float
    merchant: Merchant
    category: Optional[str] = None
    fraud: Optional[FraudScores] = None


class Account(BaseModel):
    id: str
    account_number: str
    user_id: str
    profile_ids: List[str]
    created_at: datetime


class Profile(BaseModel):
    id: str
    account_id: str
    profile_name: str
    profile_type: str
    expected_mcc: List[str]
    home_location: GeoPoint


class TransactionInitiateRequest(BaseModel):
    account_id: str
    profile_id: str
    merchant_name: str
    amount: float
    lat: float
    lng: float
    timestamp: datetime


class EnrichResponse(BaseModel):
    merchant: Merchant
    category: str


class FraudCheckResponse(BaseModel):
    fraud: FraudScores


class TransactionResponse(BaseModel):
    transaction: Transaction

