
# Troubleshooting Guide

## Webhook HTTP 401

Verify that the sender and receiver use the same
webhook signing secret.

Check whether the receiver uses the original raw
request body for signature verification.

Verify that the system clocks are synchronized.

## Webhook ConnectionError

Check whether the customer endpoint is running.

Verify DNS resolution, firewall configuration
and network connectivity.

## Webhook Timeout

Investigate customer endpoint response latency
and server capacity.

The webhook worker uses a five-second HTTP timeout
configuration.

## Webhook HTTP 429

The customer endpoint may be rate limiting requests.

Review rate limits and request processing capacity.

## Payment Completed but Webhook Missing

Retrieve the payment diagnostics.

Check whether the webhook is PENDING, DELIVERING,
RETRY or DEAD_LETTER.

Do not create another payment simply because
the webhook notification was not received.


## Payment Failed Due to Invalid Recipient

Retrieve the payment diagnostics and inspect
the failure_code and failure_reason fields.

If the failure code is INVALID_RECIPIENT:

1. Verify the intended recipient ID.
2. Correct the invalid recipient information.
3. Submit the corrected payment with a new
   idempotency key.
4. Monitor the new payment status and its
   corresponding webhook delivery.

If the webhook status is DELIVERED, no webhook
delivery remediation is required.

## Payment Failed with Unknown Root Cause

Retrieve the payment diagnostics and inspect
the recorded failure code and failure reason.

If these fields are missing or null, the exact
root cause cannot be confirmed from the
available transaction data.

Do not speculate about insufficient funds,
card details, CVV, merchant configuration
or other unsupported failure causes.

Investigate payment processor logs or obtain
additional diagnostic evidence before
recommending cause-specific remediation.