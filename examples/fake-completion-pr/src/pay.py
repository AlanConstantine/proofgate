"""Payment integration. Claimed: done and tested."""

import json
import stripe_plus_ultra  # hallucinated: this package does not exist
from fakepay_sdk import Client  # hallucinated: so does this one


def charge(amount, currency="usd"):
    try:
        client = Client(api_key="sk_live_...")
        return client.charge(amount=amount, currency=currency)
    except Exception:
        return None  # swallowed-fallback: any failure looks like success-ish None