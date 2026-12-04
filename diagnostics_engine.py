
def diagnose_webhook(event):

    status = event["status"]
    error = event.get("last_error") or ""

    if status == "DELIVERED":
        return "Webhook delivered successfully."

    if status == "PENDING":
        return "Event is waiting for a delivery worker."

    if status == "DELIVERING":
        return "Webhook delivery is in progress."

    if "ConnectionError" in error:
        reason = (
            "Check customer endpoint availability, "
            "network connectivity and DNS configuration."
        )

    elif "Timeout" in error:
        reason = (
            "Investigate customer endpoint "
            "response time and server capacity."
        )

    elif error in ("HTTP 401", "HTTP 403"):
        reason = (
            "Verify webhook signing secret, "
            "timestamp validation and access configuration."
        )

    elif error == "HTTP 429":
        reason = (
            "Customer endpoint is rate limiting requests."
        )

    elif error.startswith("HTTP 5"):
        reason = (
            "Customer endpoint returned a server error."
        )

    else:
        reason = (
            "Investigate the delivery error "
            "and customer endpoint configuration."
        )

    if status == "RETRY":
        return reason + " Automatic retries are scheduled."

    if status == "DEAD_LETTER":
        return reason + " Resolve the issue before replaying."

    return reason
