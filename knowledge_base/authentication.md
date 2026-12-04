
# API Authentication

## API Key Authentication

Clients authenticate using the X-API-Key header.

## OAuth 2.0

The payment API supports the client credentials grant.
Access tokens expire after 900 seconds.

## Authorization Scopes

- payments:read: Retrieve payment information.
- payments:write: Create payments.
- diagnostics:read: Access diagnostic information.

## Authentication Errors

HTTP 401 indicates missing, invalid or expired credentials.

HTTP 403 indicates that authentication succeeded
but the required permission is missing.

HTTP 404 may indicate that a resource does not exist
or is not accessible to the authenticated tenant.
