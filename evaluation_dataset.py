EVALUATION_DATASET = [
    {
        "id": "eval_001",
        "question": "Which algorithm is used to sign webhooks?",
        "relevant_chunks": ["webhooks.md-1"],
        "expected_answer": "HMAC-SHA256"
    },
    {
        "id": "eval_002",
        "question": "What happens if webhook delivery attempts are exhausted?",
        "relevant_chunks": [
            "webhooks.md-4",
            "webhooks.md-5"
        ],
        "expected_answer": "The event moves to DEAD_LETTER."
    },
    {
        "id": "eval_003",
        "question": "What happens if I reuse an idempotency key with a different payment amount?",
        "relevant_chunks": ["payments.md-2"],
        "expected_answer": "HTTP 409 Conflict"
    },
    {
        "id": "eval_004",
        "question": "Why is my webhook returning HTTP 401?",
        "relevant_chunks": [
            "troubleshooting.md-1",
            "webhooks.md-1",
            "webhooks.md-2"
        ],
        "expected_answer": "Check the signing secret, raw request body and timestamp validation."
    },
    {
        "id": "eval_005",
        "question": "How long is an OAuth access token valid?",
        "relevant_chunks": ["authentication.md-2"],
        "expected_answer": "900 seconds or 15 minutes"
    },
    {
        "id": "eval_006",
        "question": "What is the maximum international payment transfer limit?",
        "relevant_chunks": [],
        "expected_answer": "The available documentation does not specify a transfer limit."
    }
]