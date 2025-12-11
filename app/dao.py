import itertools
import uuid
from collections import defaultdict, deque
from datetime import datetime, timedelta
from typing import Deque, Dict, List, Optional

from app.models import Account, Merchant, Profile, Transaction


class InMemoryStore:
    def __init__(self) -> None:
        self.accounts: Dict[str, Account] = {}
        self.profiles: Dict[str, Profile] = {}
        self.transactions: Deque[Transaction] = deque(maxlen=500)
        self._seed()

    def _seed(self) -> None:
        now = datetime.utcnow()
        acct = Account(
            id="acct001",
            account_number="XXXX-XXXX-1234",
            user_id="user123",
            profile_ids=["p1", "p2", "p3"],
            created_at=now,
        )
        self.accounts[acct.id] = acct
        profiles = [
            Profile(
                id="p1",
                account_id=acct.id,
                profile_name="Personal",
                profile_type="personal",
                expected_mcc=["5411", "5814"],
                home_location={"lat": 8.52, "lng": 76.93},
            ),
            Profile(
                id="p2",
                account_id=acct.id,
                profile_name="Work",
                profile_type="business",
                expected_mcc=["4111", "5732"],
                home_location={"lat": 12.97, "lng": 77.59},
            ),
            Profile(
                id="p3",
                account_id=acct.id,
                profile_name="Side-hustle",
                profile_type="business",
                expected_mcc=["5999", "6051"],
                home_location={"lat": 40.71, "lng": -74.0},
            ),
        ]
        for p in profiles:
            self.profiles[p.id] = p

        # Seed some history for rolling stats
        merchant = Merchant(name="Pizza Hut", mcc="5814", industry="Restaurants", location=None)
        for i in range(8):
            txn = Transaction(
                id=str(uuid.uuid4()),
                account_id=acct.id,
                profile_id="p1",
                timestamp=now - timedelta(hours=24 - i * 2),
                amount=300 + i * 10,
                merchant=merchant,
                category="Food",
                fraud=None,
            )
            self.transactions.append(txn)

    def get_account(self, account_id: str) -> Optional[Account]:
        return self.accounts.get(account_id)

    def get_profile(self, profile_id: str) -> Optional[Profile]:
        return self.profiles.get(profile_id)

    def add_transaction(self, txn: Transaction) -> Transaction:
        self.transactions.append(txn)
        return txn

    def recent_transactions(self, limit: int = 20) -> List[Transaction]:
        return list(itertools.islice(reversed(self.transactions), 0, limit))

    def transactions_for_profile(self, profile_id: str, window_minutes: int | None = None) -> List[Transaction]:
        if window_minutes is None:
            return [t for t in self.transactions if t.profile_id == profile_id]
        cutoff = datetime.utcnow() - timedelta(minutes=window_minutes)
        return [t for t in self.transactions if t.profile_id == profile_id and t.timestamp >= cutoff]

    def rolling_stats(self, profile_id: str) -> tuple[float, float]:
        txns = self.transactions_for_profile(profile_id)
        if not txns:
            return 0.0, 1.0
        amounts = [t.amount for t in txns]
        mean = sum(amounts) / len(amounts)
        variance = sum((a - mean) ** 2 for a in amounts) / len(amounts)
        std = variance ** 0.5 or 1.0
        return mean, std


store = InMemoryStore()

