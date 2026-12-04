
# Webhook Integration Guide

## Webhook Signature Verification

Webhook requests are signed using HMAC-SHA256.

The signature is calculated using the shared secret
and the message formed by joining the timestamp,
a period, and the raw request body.

The receiver must validate the signature using
the original request body.

## Timestamp Validation

Webhook timestamps must be within 300 seconds
of the receiver's current time.

## Duplicate Events

Webhook delivery follows an at-least-once delivery
model. Consumers must deduplicate events using event_id.

## Retry Policy

Connection failures, timeouts, HTTP 408,
HTTP 429 and HTTP 5xx responses are retryable.

Retries use exponential backoff with jitter.

The maximum number of delivery attempts is five.

## Dead Letter Events

Events that exhaust their retry attempts or encounter
a non-retryable error enter the DEAD_LETTER state.

Resolve the underlying issue before manually
replaying the event.
