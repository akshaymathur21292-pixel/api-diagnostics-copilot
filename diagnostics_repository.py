
from database import get_connection
import requests

from diagnostics_client import fetch_payment_diagnostics
from diagnostics_engine import diagnose_webhook

def get_payment_diagnostics(tenant, payment_id):

    conn = get_connection()

    try:
        conn.execute("BEGIN")

        payment = conn.execute("""
            SELECT
                payment_id,
                tenant,
                amount,
                currency,
                recipient_id,
                status,
                failure_code,
                failure_reason,
                created_at,
                processing_started_at,
                completed_at,
                processing_attempts
            FROM payments
            WHERE payment_id = ?
            AND tenant = ?
        """, (payment_id, tenant)).fetchone()

        if payment is None:
            return None

        events = conn.execute("""
            SELECT
                event_id,
                event_type,
                status,
                attempts,
                created_at,
                delivered_at,
                last_error,
                next_retry_at
            FROM outbox
            WHERE payment_id = ?
              AND tenant = ?
            ORDER BY created_at
        """, (payment_id, tenant)).fetchall()

        return {
            "payment": dict(payment),
            "webhooks": [
                dict(event) for event in events
            ]
        }

    finally:
        conn.close()


def search_payments(
    tenant,
    status=None,
    webhook_status=None,
    amount=None,
    currency=None,
    recipient_id=None,
    created_after=None,
    min_webhook_attempts=None,
    limit=10
):
    conn = get_connection()

    try:
        query = """
            SELECT
                p.payment_id,
                p.amount,
                p.currency,
                p.recipient_id,
                p.status,
                p.created_at,
                p.completed_at
            FROM payments p
            WHERE p.tenant = ?
        """

        params = [tenant]

        if status:
            query += " AND p.status = ?"
            params.append(status.upper())

        if amount is not None:
            query += " AND CAST(p.amount AS NUMERIC) = CAST(? AS NUMERIC)"
            params.append(str(amount))

        if currency:
            query += " AND p.currency = ?"
            params.append(currency.upper())

        if recipient_id:
            query += " AND p.recipient_id = ?"
            params.append(recipient_id)

        if created_after:
            query += " AND p.created_at >= ?"
            params.append(created_after)

        if webhook_status or min_webhook_attempts is not None:

            query += """
                AND EXISTS (
                    SELECT 1
                    FROM outbox o
                    WHERE o.payment_id = p.payment_id
                    AND o.tenant = p.tenant
            """

            if webhook_status:
                query += " AND o.status = ?"
                params.append(webhook_status.upper())

            if min_webhook_attempts is not None:
                query += " AND o.attempts >= ?"
                params.append(min_webhook_attempts)

            query += ")"

        query += " ORDER BY p.created_at DESC LIMIT ?"
        params.append(max(1, min(limit, 50)))

        rows = conn.execute(query, params).fetchall()

        return [dict(row) for row in rows]

    finally:
        conn.close()