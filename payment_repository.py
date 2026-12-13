
import uuid
import time
from datetime import datetime, timezone
from database import get_connection
from outbox_repository import create_outbox_event

class IdempotencyConflict(Exception):
    pass


def format_payment(row):
    return {
        "payment_id": row["payment_id"],
        "amount": row["amount"],
        "currency": row["currency"],
        "recipient_id": row["recipient_id"],
        "status": row["status"],
        "created_at": row["created_at"]
    }


def create_payment(tenant, idempotency_key, request_hash, payment):
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        existing = conn.execute("""
            SELECT * FROM payments
            WHERE tenant = ? AND idempotency_key = ?
        """, (tenant, idempotency_key)).fetchone()

        if existing:
            if existing["request_hash"] != request_hash:
                raise IdempotencyConflict(
                    "Idempotency key reused with different payload"
                )

            conn.commit()
            return format_payment(existing)

        payment_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        conn.execute("""
            INSERT INTO payments (
                payment_id,
                tenant,
                amount,
                currency,
                recipient_id,
                status,
                created_at,
                idempotency_key,
                request_hash
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            payment_id,
            tenant,
            str(payment["amount"]),
            payment["currency"],
            payment["recipient_id"],
            "PENDING",
            created_at,
            idempotency_key,
            request_hash
        ))

        row = conn.execute("""
            SELECT * FROM payments
            WHERE payment_id = ? AND tenant = ?
        """, (payment_id, tenant)).fetchone()

        conn.commit()
        return format_payment(row)

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def get_payment(tenant, payment_id):
    conn = get_connection()

    try:
        row = conn.execute("""
            SELECT * FROM payments
            WHERE tenant = ? AND payment_id = ?
        """, (tenant, payment_id)).fetchone()

        return format_payment(row) if row else None

    finally:
        conn.close()

def claim_payment(worker_id, lease_seconds=30):
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        current_time = time.time()

        row = conn.execute("""
            SELECT * FROM payments
            WHERE status = 'PENDING'
            OR (
                status = 'PROCESSING'
                AND lease_expires_at <= ?
            )
            ORDER BY created_at ASC
            LIMIT 1
        """, (current_time,)).fetchone()

        if row is None:
            conn.commit()
            return None

        claim_token = str(uuid.uuid4())
        lease_expires_at = current_time + lease_seconds

        conn.execute("""
            UPDATE payments
            SET status = 'PROCESSING',
                worker_id = ?,
                claim_token = ?,
                lease_expires_at = ?,
                processing_started_at = ?,
                processing_attempts = processing_attempts + 1
            WHERE payment_id = ?
        """, (
            worker_id,
            claim_token,
            lease_expires_at,
            datetime.now(timezone.utc).isoformat(),
            row["payment_id"]
        ))

        claimed = conn.execute("""
            SELECT * FROM payments
            WHERE payment_id = ?
        """, (row["payment_id"],)).fetchone()

        conn.commit()

        return dict(claimed)

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def renew_lease(payment_id, claim_token, lease_seconds=30):
    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        current_time = time.time()
        new_expiry = current_time + lease_seconds

        cursor = conn.execute("""
            UPDATE payments
            SET lease_expires_at = ?
            WHERE payment_id = ?
            AND claim_token = ?
            AND status = 'PROCESSING'
            AND lease_expires_at > ?
        """, (
            new_expiry,
            payment_id,
            claim_token,
            current_time
        ))

        conn.commit()
        return cursor.rowcount == 1

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()



def finalize_payment(
    payment_id,
    claim_token,
    status,
    failure_code=None,
    failure_reason=None
    ):

    if status not in ("COMPLETED", "FAILED"):
        raise ValueError("Invalid terminal payment status")

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        current_time = time.time()

        completed_at = (
            datetime.now(timezone.utc).isoformat()
            if status == "COMPLETED"
            else None
        )

        cursor = conn.execute("""
            UPDATE payments
            SET status = ?,
                completed_at = ?,
                failure_code = ?,
                failure_reason = ?,
                worker_id = NULL,
                claim_token = NULL,
                lease_expires_at = NULL
            WHERE payment_id = ?
            AND claim_token = ?
            AND status = 'PROCESSING'
            AND lease_expires_at > ?
        """, (
            status,
            completed_at,
            failure_code,
            failure_reason,
            payment_id,
            claim_token,
            current_time
        ))

        if cursor.rowcount != 1:
            conn.rollback()
            return False

        payment = conn.execute("""
            SELECT * FROM payments
            WHERE payment_id = ?
        """, (payment_id,)).fetchone()

        event_type = f"payment.{status.lower()}"

        create_outbox_event(
            conn,
            payment,
            event_type
        )

        conn.commit()

        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def complete_payment(payment_id, claim_token):
    return finalize_payment(
        payment_id,
        claim_token,
        "COMPLETED"
    )


def fail_payment(
    payment_id,
    claim_token,
    failure_code=None,
    failure_reason=None
    ):
    return finalize_payment(
        payment_id,
        claim_token,
        "FAILED",
        failure_code=failure_code,
        failure_reason=failure_reason
    )
