"""
Demo script to exercise the FastAPI POC endpoints.
- Uses stub Mastercard Places by default (MC_MODE=stub).
- Set MC_* env vars and MC_MODE=live to hit real Mastercard Places.
"""

import datetime as dt
import os
import uuid

import requests


BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")


def post(path: str, payload: dict):
    url = f"{BASE_URL}{path}"
    r = requests.post(url, json=payload, timeout=10)
    r.raise_for_status()
    return r.json()


def demo_initiate_safe():
    payload = {
        "account_id": "acct001",
        "profile_id": "p1",
        "merchant_name": "Pizza Hut",
        "amount": 450,
        "lat": 8.52,
        "lng": 76.93,
        "timestamp": dt.datetime.utcnow().isoformat() + "Z",
    }
    print("SAFE tx ->", post("/transaction/initiate", payload))


def demo_initiate_risky():
    payload = {
        "account_id": "acct001",
        "profile_id": "p1",
        "merchant_name": "Crypto-Ex",
        "amount": 5000,
        "lat": 40.71,
        "lng": -74.0,
        "timestamp": (dt.datetime.utcnow().replace(hour=2, minute=0, second=0, microsecond=0)).isoformat() + "Z",
    }
    print("RISKY tx ->", post("/transaction/initiate", payload))


def demo_enrich():
    print("Enrich ->", post("/transaction/enrich", {"merchant_name": "Pizza Hut"}))


def demo_fraud_check():
    payload = {
        "profile_id": "p1",
        "merchant_name": "Pizza Hut",
        "amount": 1200,
        "timestamp": dt.datetime.utcnow().isoformat() + "Z",
    }
    print("Fraud check ->", post("/fraud/check", payload))


if __name__ == "__main__":
    demo_enrich()
    demo_fraud_check()
    demo_initiate_safe()
    demo_initiate_risky()

