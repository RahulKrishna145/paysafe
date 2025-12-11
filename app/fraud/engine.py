from app.config import settings
from app.dao import store
from app.fraud import ml_anomaly, rules
from app.models import FraudScores, Merchant, Profile


def compute_scores(profile: Profile, merchant: Merchant, amount: float, timestamp) -> FraudScores:
    reasons: list[str] = []
    total_rule_score = 0

    for score, reason in (
        rules.rule_mcc_mismatch(profile, merchant),
        rules.rule_geo_anomaly(profile, merchant),
        rules.rule_high_risk_mcc(merchant),
        rules.rule_odd_hour(timestamp),
        rules.rule_velocity(
            store.transactions_for_profile(profile.id, window_minutes=settings.velocity_window_minutes)
        ),
    ):
        total_rule_score += score
        if reason:
            reasons.append(reason)

    ml_score, ml_reason = ml_anomaly.ml_score(profile.id, amount)
    if ml_reason:
        reasons.append(ml_reason)

    final = total_rule_score + ml_score
    return FraudScores(
        sender_score=total_rule_score,  # same rules for sender in this POC
        receiver_score=0,
        final_score=final,
        is_fraud=final >= 70,
        reasons=reasons,
    )

