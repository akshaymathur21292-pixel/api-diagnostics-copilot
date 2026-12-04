
import os
import time
import uuid
import json
import hmac
import hashlib
import requests

URL = "http://127.0.0.1:8001/webhooks/payments"

SECRET = os.environ["WEBHOOK_SECRET"].encode("utf-8")

event = {
    "event_id": str(uuid.uuid4()),
    "event_type": "payment.completed",
    "data": {
        "payment_id": str(uuid.uuid4()),
        "amount": "100.00",
        "currency": "USD",
        "status": "COMPLETED"
    }
}

payload = json.dumps(event).encode("utf-8")


def generate_headers(body, timestamp):

    message = timestamp.encode("utf-8") + b"." + body

    signature = hmac.new(
        SECRET,
        message,
        hashlib.sha256
    ).hexdigest()

    return {
        "Content-Type": "application/json",
        "X-Webhook-Signature": signature,
        "X-Webhook-Timestamp": timestamp,
        "X-Event-ID": event["event_id"]
    }


def send(body, headers):

    response = requests.post(
        URL,
        data=body,
        headers=headers,
        timeout=5
    )

    print(response.status_code, response.json())

    return response


timestamp = str(int(time.time()))
headers = generate_headers(payload, timestamp)


# Test 1: Valid event

print("\nTest 1: Valid event")

response = send(payload, headers)

assert response.status_code == 200
assert response.json()["duplicate"] is False


# Test 2: Duplicate event

print("\nTest 2: Duplicate event")

response = send(payload, headers)

assert response.status_code == 200
assert response.json()["duplicate"] is True


# Test 3: Tampered payload

print("\nTest 3: Tampered payload")

modified_payload = payload.replace(
    b"100.00",
    b"999.00"
)

response = send(modified_payload, headers)

assert response.status_code == 401


# Test 4: Expired timestamp

print("\nTest 4: Expired timestamp")

old_timestamp = str(int(time.time()) - 600)

old_headers = generate_headers(
    payload,
    old_timestamp
)

response = send(payload, old_headers)

assert response.status_code == 401


# Test 5: Mismatched event ID

print("\nTest 5: Mismatched event ID")

wrong_headers = headers.copy()
wrong_headers["X-Event-ID"] = str(uuid.uuid4())

response = send(payload, wrong_headers)

assert response.status_code == 400


print("\nPASS: All webhook receiver tests")
