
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
