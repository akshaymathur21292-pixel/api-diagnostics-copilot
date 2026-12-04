
import os
import time
import uuid
import hmac
import hashlib
import logging
import requests

from database import init_db
from outbox_repository import (
    claim_event,
    mark_delivered,
    mark_delivery_failed
)

WORKER_ID = f"webhook-{uuid.uuid4().hex[:8]}"

WEBHOOK_URL = os.environ["WEBHOOK_URL"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]

POLL_INTERVAL = 2
LEASE_SECONDS = 30
HTTP_TIMEOUT = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def generate_signature(payload, timestamp):

    message = f"{timestamp}.{payload}"

    return hmac.new(
        WEBHOOK_SECRET.encode("utf-8"),
        message.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()


def deliver_event(event):

    event_id = event["event_id"]
    claim_token = event["claim_token"]
    payload = event["payload"]

    timestamp = str(int(time.time()))

    signature = generate_signature(payload, timestamp)

    headers = {
        "Content-Type": "application/json",
        "X-Webhook-Signature": signature,
        "X-Webhook-Timestamp": timestamp,
        "X-Event-ID": event_id
    }

    logger.info(
        "Delivering event %s | attempt=%s",
        event_id,
        event["attempts"]
    )

    try:
        response = requests.post(
            WEBHOOK_URL,
            data=payload.encode("utf-8"),
            headers=headers,
            timeout=HTTP_TIMEOUT,
            allow_redirects=False
        )

    except requests.RequestException as error:

        updated = mark_delivery_failed(
            event_id,
            claim_token,
            type(error).__name__,
            retryable=True
        )

    else:
        status_code = response.status_code

        if 200 <= status_code < 300:

            updated = mark_delivered(
                event_id,
                claim_token
            )

        else:

            retryable = (
                status_code in (408, 429)
                or 500 <= status_code < 600
            )

            updated = mark_delivery_failed(
                event_id,
                claim_token,
                f"HTTP {status_code}",
                retryable=retryable
            )

        logger.info(
            "Event %s | HTTP %s",
            event_id,
            status_code
        )

    if not updated:
        logger.warning(
            "Ownership lost for event %s",
            event_id
        )


def run_worker():

    init_db()

    logger.info(
        "Webhook worker started: %s",
        WORKER_ID
    )

    while True:

        try:
            event = claim_event(
                WORKER_ID,
                LEASE_SECONDS
            )

            if event is None:
                time.sleep(POLL_INTERVAL)
                continue

            deliver_event(event)

        except Exception:
            logger.exception("Unexpected worker error")
            time.sleep(POLL_INTERVAL)


if __name__ == "__main__":

    try:
        run_worker()

    except KeyboardInterrupt:
        logger.info("Webhook worker stopped")
