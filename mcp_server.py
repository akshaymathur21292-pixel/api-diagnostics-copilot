from pathlib import Path
from dotenv import load_dotenv
from diagnostics_client import find_payments
# Load environment variables explicitly
ENV_PATH = Path(__file__).parent / ".env.local"
load_dotenv(ENV_PATH)

from mcp.server.fastmcp import FastMCP
from diagnostics_client import fetch_payment_diagnostics
from vector_store import VectorStore

mcp = FastMCP("API Diagnostics Copilot")

vector_store = None


@mcp.tool()
@mcp.tool()
def get_payment_diagnostics(payment_id: str) -> dict:
    """
    Retrieve detailed payment processing and webhook
    delivery diagnostics for a known payment ID.

    Returns:
    - Payment status and amount
    - Recipient ID
    - Payment failure code and failure reason, if recorded
    - Payment processing attempts
    - Webhook delivery status
    - Webhook delivery attempt count
    - Last recorded webhook error
    - Webhook delivery timestamp

    Use this tool to investigate payment failures,
    identify recorded root causes and distinguish
    payment processing failures from webhook failures.

    If the failure code or failure reason is missing,
    do not infer a definitive root cause.

    Use this tool whenever the user requests webhook
    attempt counts or other details that are missing
    from search_payments results.

    For multiple matching payments, call this tool
    for each payment as needed.
    """
    return fetch_payment_diagnostics(payment_id)


@mcp.tool()
def search_documentation(query: str) -> list[dict]:
    """
    Search API integration documentation for information
    about authentication, payments, webhooks and
    troubleshooting.
    """
    global vector_store

    if vector_store is None:
        vector_store = VectorStore()

    return vector_store.search(query, top_k=3)



@mcp.tool()
def search_payments(
    status: str | None = None,
    webhook_status: str | None = None,
    amount: float | None = None,
    currency: str | None = None,
    recipient_id: str | None = None,
    created_after: str | None = None,
    min_webhook_attempts: int | None = None,
    limit: int = 10
) -> dict:
    """
    Discover payments when the payment ID is unknown.

    Payment statuses:
    PENDING, PROCESSING, COMPLETED, FAILED.

    Webhook statuses:
    PENDING, DELIVERING, DELIVERED, RETRY, DEAD_LETTER.

    created_after must use the same UTC ISO timestamp
    format as the stored payment timestamps.

    min_webhook_attempts:
    Minimum number of recorded webhook delivery
    attempts, inclusive.

    For webhooks delivered after multiple attempts,
    use webhook_status="DELIVERED" and
    min_webhook_attempts=2.

    Returns matching payments ordered from newest
    to oldest. Maximum 50 results.

    Use get_payment_diagnostics to investigate
    individual matching payments.
    """

    return find_payments(
        status=status,
        webhook_status=webhook_status,
        amount=amount,
        currency=currency,
        recipient_id=recipient_id,
        created_after=created_after,
        min_webhook_attempts=min_webhook_attempts,
        limit=limit
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")