import asyncio
from typing import Any, Dict

import requests
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.serialization import pkcs12
from requests_oauthlib import OAuth1

from app.config import settings
from app.models import GeoPoint, Merchant


STUB_MERCHANTS = {
    "pizza hut": Merchant(
        name="Pizza Hut",
        mcc="5814",
        industry="Restaurants",
        location=GeoPoint(lat=40.7128, lng=-74.0060),
    ),
    "uber": Merchant(
        name="Uber",
        mcc="4111",
        industry="Transport",
        location=GeoPoint(lat=40.7128, lng=-74.0),
    ),
    "walmart": Merchant(
        name="Walmart",
        mcc="5411",
        industry="Groceries",
        location=GeoPoint(lat=40.0, lng=-73.5),
    ),
    "crypto-ex": Merchant(
        name="Crypto-Ex",
        mcc="6051",
        industry="Quasi Cash",
        location=GeoPoint(lat=37.7749, lng=-122.4194),
    ),
}


async def fetch_merchant(merchant_name: str) -> Merchant:
    """
    Mastercard Places lookup.
    - stub mode: returns deterministic test data
    - live mode: signs request with OAuth1 (RSA-SHA1) using .p12 cert
    """
    key = merchant_name.strip().lower()
    if settings.mc_mode == "live":
        return await asyncio.to_thread(_fetch_live_places, merchant_name)
    return STUB_MERCHANTS.get(
        key,
        Merchant(name=merchant_name, mcc="5999", industry="Misc", location=None),
    )


def _load_private_key_pem(p12_path: str, password: str | None) -> str:
    with open(p12_path, "rb") as fh:
        data = fh.read()
    key, _cert, _addl = pkcs12.load_key_and_certificates(
        data, password.encode() if password else None
    )
    if key is None:
        raise ValueError("No private key found in p12 bundle.")
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    return pem.decode()


def _fetch_live_places(merchant_name: str) -> Merchant:
    if not (settings.mc_consumer_key and settings.mc_p12_path):
        raise RuntimeError("MC_CONSUMER_KEY and MC_P12_PATH must be set for live mode.")

    private_key_pem = _load_private_key_pem(settings.mc_p12_path, settings.mc_p12_password)
    url = f"{settings.mc_base_url.rstrip('/')}{settings.mc_places_path}"
    params = {"format": "json", "MerchantName": merchant_name}

    oauth = OAuth1(
        client_key=settings.mc_consumer_key,
        rsa_key=private_key_pem,
        signature_method="RSA-SHA1",
    )

    resp = requests.get(url, params=params, auth=oauth, timeout=10)
    resp.raise_for_status()
    data: Dict[str, Any] = resp.json()

    # Minimal parsing; adjust keys to match actual Places response shape.
    first = (
        data.get("results")
        or data.get("Locations")
        or data.get("sites")
        or [{}]
    )[0]
    mcc = str(first.get("mcc") or first.get("MCC") or "5999")
    industry = first.get("industry") or first.get("MerchantCategory") or None
    loc = first.get("location") or first.get("Location") or {}
    merchant_loc = None
    if isinstance(loc, dict) and {"latitude", "longitude"} <= set(loc.keys()):
        merchant_loc = GeoPoint(lat=float(loc["latitude"]), lng=float(loc["longitude"]))

    return Merchant(
        name=first.get("name") or first.get("MerchantName") or merchant_name,
        mcc=mcc,
        industry=industry,
        location=merchant_loc,
    )

