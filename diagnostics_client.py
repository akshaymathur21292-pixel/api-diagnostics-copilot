
import os
import requests

BASE_URL = os.getenv(
    "PAYMENTS_API_URL",
    "http://127.0.0.1:8000"
)


def fetch_payment_diagnostics(payment_id):

    response = requests.get(
        f"{BASE_URL}/diagnostics/payments/{payment_id}",
        headers={
            "X-API-Key": os.environ["PAYMENTS_API_KEY"]
        },
        timeout=5
    )

    response.raise_for_status()

    return response.json()

def find_payments(**filters):

    params = {
        key: value
        for key, value in filters.items()
        if value is not None
    }

    response = requests.get(
        f"{BASE_URL}/diagnostics/payments",
        headers={
            "X-API-Key": os.environ["PAYMENTS_API_KEY"]
        },
        params=params,
        timeout=5
    )

    response.raise_for_status()

    return response.json()