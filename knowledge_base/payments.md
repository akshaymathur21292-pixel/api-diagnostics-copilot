
# Payment Processing

## Payment Lifecycle

Payments are initially created in PENDING status.

A background worker claims the payment and changes
its status to PROCESSING.

Payments eventually transition to COMPLETED or FAILED.

## Idempotency

Clients must provide an Idempotency-Key header
when creating payments.

Retrying the same request with the same key
returns the existing payment.

Reusing a key with a different payload returns HTTP 409.

## Transactional Outbox

The terminal payment status and corresponding
webhook event are committed in the same database
transaction.

Webhook delivery occurs asynchronously.

A completed payment does not necessarily mean
that its webhook has been delivered.

## Payment Failure Diagnostics

A payment may transition to FAILED when the
payment processor encounters a business failure.

The diagnostics API provides the following fields:

- recipient_id: The specified payment recipient.
- failure_code: Machine-readable failure classification.
- failure_reason: Human-readable failure explanation.

These fields describe payment processing failures,
not webhook delivery failures.

Failure codes and reasons may be unavailable for
payments processed before failure tracking was introduced.

## Invalid Recipient

Failure code: INVALID_RECIPIENT

In the simulated payment platform, a recipient ID
of invalid-recipient triggers a payment failure.

Verify and correct the recipient ID before
submitting a new payment request.

Use a new idempotency key when submitting
the corrected payment request.

Do not retry the unchanged invalid request.

## Payment Failure and Webhook Delivery

Payment processing and webhook delivery have
independent statuses.

A FAILED payment with a DELIVERED webhook means
the payment failed, but the failure notification
was successfully delivered to the receiving system.

Successful webhook delivery does not indicate
successful payment processing.