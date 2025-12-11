from datetime import datetime
from typing import List, Tuple

from app.config import settings
from app.models import Merchant, Profile, Transaction
from app.utils.geo import haversine_km


def rule_mcc_mismatch(profile: Profile, merchant: Merchant) -> Tuple[int, str | None]:
    if merchant.mcc not in profile.expected_mcc:
        return 20, "MCC_MISMATCH"
    return 0, None


def rule_geo_anomaly(profile: Profile, merchant: Merchant) -> Tuple[int, str | None]:
    if not merchant.location:
        return 0, None
    dist = haversine_km(
        profile.home_location.lat,
        profile.home_location.lng,
        merchant.location.lat,
        merchant.location.lng,
    )
    if dist > settings.geo_km_threshold:
        return 30, "GEO_ANOMALY"
    return 0, None


def rule_odd_hour(ts: datetime) -> Tuple[int, str | None]:
    hour = ts.hour
    start, end = settings.odd_hours
    if start <= hour < end:
        return 10, "ODD_HOUR"
    return 0, None


def rule_high_risk_mcc(merchant: Merchant) -> Tuple[int, str | None]:
    if merchant.mcc in settings.mcc_high_risk:
        return 10, "HIGH_RISK_MCC"
    return 0, None


def rule_velocity(transactions: List[Transaction], threshold: int = 3) -> Tuple[int, str | None]:
    if len(transactions) >= threshold:
        return 20, "VELOCITY_SPIKE"
    return 0, None

