import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    mc_mode: str = os.getenv("MC_MODE", "stub")  # stub or live
    mc_api_key: str | None = os.getenv("MC_API_KEY")
    mc_base_url: str = os.getenv("MC_BASE_URL", "https://sandbox.api.mastercard.com/places")
    mc_places_path: str = os.getenv("MC_PLACES_PATH", "/placesapi/locations/search")
    mc_consumer_key: str | None = os.getenv("MC_CONSUMER_KEY")
    mc_p12_path: str | None = os.getenv("MC_P12_PATH")
    mc_p12_password: str | None = os.getenv("MC_P12_PASSWORD")
    use_in_memory: bool = os.getenv("USE_IN_MEMORY", "true").lower() == "true"
    velocity_window_minutes: int = int(os.getenv("VELOCITY_WINDOW_MIN", "10"))
    odd_hours: tuple[int, int] = (0, 4)
    geo_km_threshold: float = float(os.getenv("GEO_KM_THRESHOLD", "200.0"))
    mcc_high_risk: tuple[str, ...] = tuple(
        os.getenv("MCC_HIGH_RISK", "7995,4829,6051,7800").split(",")
    )


settings = Settings()

