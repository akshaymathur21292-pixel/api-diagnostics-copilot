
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
