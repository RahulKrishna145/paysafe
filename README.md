# Smart Transaction Categorization & Fraud Detection (POC)

FastAPI proof-of-concept for a Mastercard-aligned fintech fraud engine. Everything is simulated locally: Mastercard Places enrichment is stubbed, Mongo is replaced with in-memory stores (can swap to Mongo easily), and a lightweight rule+ML hybrid scores each transaction.

## Quick start
```
python -m venv .venv
.venv\Scripts\activate          # on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Demo flow
1) `POST /transaction/initiate` with `accountId`, `profileId`, `merchantName`, `amount`, `lat`, `lng`, `timestamp`.
2) Backend enriches merchant (stubbed Places), maps MCC→category, runs fraud engine (rules + z-score ML), persists to in-memory store, and returns the transaction with scores.
3) Use `GET /transactions/recent` to see the last transactions and their flags.
4) Adjust inputs to trigger rules:
   - Far location from profile home (geo anomaly)
   - Odd hour (00:00–04:00)
   - Velocity (many txns in 10 minutes)
   - High-risk MCC list
   - MCC mismatch for the profile

## Config
- `.env` (optional): `MC_MODE=stub` or `live`, `MC_API_KEY`, `MC_BASE_URL`
- Toggle `USE_IN_MEMORY=true` to keep data in memory (default). Swap `dao.py` to Mongo by replacing the storage layer.

## Testing seeds
Seed data creates two accounts, three profiles, and some history so rolling stats work. See `app/dao.py`.

## Tech stack
- Python 3.11, FastAPI, Pydantic, httpx, numpy, geopy
- In-memory persistence (easily replaceable with Mongo Motor)
- Simple ML: rolling mean/std z-score; rule scores compose final fraud score.

## Notes for interview
- Shows Mastercard Places alignment via stub module
- Dual scoring (sender/receiver) supported by reusing the same engine with different profiles
- Clear API contract (`/transaction/initiate`, `/transaction/enrich`, `/fraud/check`, `/transaction/complete`, `/transactions/recent`)

