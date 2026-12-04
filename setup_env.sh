#!/bin/bash

# Generate local credentials without overwriting
# existing configuration.

set -e

cd "$(dirname "$0")"

if [ ! -f .env.local ]; then

    umask 077

    python3 - <<'PY'
import secrets

with open(".env.local", "x") as f:
    for name in [
        "PAYMENTS_API_KEY",
        "JWT_SECRET",
        "OAUTH_CLIENT_SECRET",
        "OAUTH_CLIENT_SECRET_B",
        "WEBHOOK_SECRET"
    ]:
        f.write(
            f"export {name}={secrets.token_hex(32)}\n"
        )

    f.write(
        "export WEBHOOK_URL="
        "http://127.0.0.1:8001/webhooks/payments\n"
    )

    f.write(
        "export PAYMENTS_API_URL="
        "http://127.0.0.1:8000\n"
    )

    f.write(
        "export OLLAMA_URL="
        "http://127.0.0.1:11434\n"
    )

    f.write("export LLM_MODEL=qwen3:8b\n")
PY

    echo "Local configuration created."

else

    echo "Existing configuration preserved."

fi

echo "Run: source .env.local"