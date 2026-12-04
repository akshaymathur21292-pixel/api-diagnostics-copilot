
import os
import time
import hmac
import hashlib
import json

from fastapi import FastAPI, Request, Header, HTTPException
from starlette.concurrency import run_in_threadpool

from receiver_database import init_db
from receiver_repository import store_event

app = FastAPI(title="Customer Webhook Receiver")

SECRET = os.environ["WEBHOOK_SECRET"].encode("utf-8")

TIMESTAMP_TOLERANCE = 300

init_db()


@app.post("/webhooks/payments")
async def receive(
    request: Request,
    x_webhook_signature: str = Header(...),
    x_webhook_timestamp: str = Header(...),
    x_event_id: str = Header(...)
):

    raw = await request.body()

    # 1. Validate timestamp

    try:
        timestamp = int(x_webhook_timestamp)
    except ValueError:
        raise HTTPException(400, "Invalid timestamp")

    if abs(time.time() - timestamp) > TIMESTAMP_TOLERANCE:
        raise HTTPException(401, "Timestamp outside tolerance")

    # 2. Verify HMAC signature

    message = (
        x_webhook_timestamp.encode("utf-8")
        + b"."
        + raw
    )

    expected_signature = hmac.new(
        SECRET,
        message,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(
        expected_signature,
        x_webhook_signature
    ):
        raise HTTPException(401, "Invalid signature")

    # 3. Validate event payload

    try:
        event = json.loads(raw)

        event_id = event["event_id"]
        event_type = event["event_type"]
        payment_id = event["data"]["payment_id"]
        status = event["data"]["status"]

        if not isinstance(event_id, str) or not event_id:
            raise ValueError()

        if event_id != x_event_id:
            raise ValueError()

        if not isinstance(payment_id, str) or not payment_id:
            raise ValueError()

        if event_type not in (
            "payment.completed",
            "payment.failed"
        ):
            raise ValueError()

        if event_type != f"payment.{status.lower()}":
            raise ValueError()

    except (ValueError, KeyError, TypeError, AttributeError):
        raise HTTPException(400, "Invalid event payload")

    # 4. Persist and deduplicate

    inserted = await run_in_threadpool(
        store_event,
        event,
        raw.decode("utf-8")
    )

    # 5. Acknowledge successful receipt

    return {
        "accepted": True,
        "duplicate": not inserted,
        "event_id": event_id
    }
