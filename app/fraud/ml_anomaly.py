from app.dao import store


def ml_score(profile_id: str, amount: float) -> tuple[float, str | None]:
    """
    Lightweight ML-ish anomaly: z-score on amount vs rolling mean/std.
    Returns (score, reason).
    """
    mean, std = store.rolling_stats(profile_id)
    z = abs(amount - mean) / std
    # Map z to 0-40
    score = min(40.0, z * 10)
    reason = "ML_DEVIATION" if score >= 10 else None
    return score, reason

