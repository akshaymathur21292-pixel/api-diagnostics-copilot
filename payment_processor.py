
import time
import uuid
import logging

from database import init_db
from payment_repository import (
    claim_payment,
    renew_lease,
    complete_payment,
    fail_payment
)

WORKER_ID = f"worker-{uuid.uuid4().hex[:8]}"
POLL_INTERVAL = 2
LEASE_SECONDS = 30
PROCESSING_SECONDS = 5

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def execute_payment(payment):
    """
    Simulate execution through an external payment system.
    No actual money is transferred.
    """

    time.sleep(PROCESSING_SECONDS)

    if payment["recipient_id"] == "invalid-recipient":
        return {
            "success": False,
            "failure_code": "INVALID_RECIPIENT",
            "failure_reason": "The specified recipient is invalid."
        }

    return {
        "success": True,
        "failure_code": None,
        "failure_reason": None
    }


def process_payment(payment):
    payment_id = payment["payment_id"]
    claim_token = payment["claim_token"]

    logger.info(
        "Processing payment %s | attempt=%s",
        payment_id,
        payment["processing_attempts"]
    )

    if not renew_lease(
        payment_id,
        claim_token,
        LEASE_SECONDS
    ):
        logger.warning("Ownership lost: %s", payment_id)
        return

    result = execute_payment(payment)

    if result["success"]:
        updated = complete_payment(payment_id, claim_token)
        status = "COMPLETED"
    else:
        updated = fail_payment(
            payment_id,
            claim_token,
            failure_code=result["failure_code"],
            failure_reason=result["failure_reason"]
        )
        status = "FAILED"

    if updated:
        logger.info("Payment %s: %s", payment_id, status)
    else:
        logger.warning(
            "Unable to update payment %s: ownership lost",
            payment_id
        )


def run_worker():
    init_db()

    logger.info("Payment processor started: %s", WORKER_ID)

    while True:
        try:
            payment = claim_payment(
                WORKER_ID,
                LEASE_SECONDS
            )

            if payment is None:
                time.sleep(POLL_INTERVAL)
                continue

            process_payment(payment)

        except Exception:
            logger.exception("Unexpected processing error")
            time.sleep(POLL_INTERVAL)


if __name__ == "__main__":
    try:
        run_worker()
    except KeyboardInterrupt:
        logger.info("Payment processor stopped")
