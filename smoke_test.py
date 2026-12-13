import time
import os
import uuid
import httpx


BASE_URL = "http://127.0.0.1:8000"
def wait_for_diagnostics(
    client,
    payment_id,
    headers,
    expected_status,
    expected_webhook=None,
    timeout=60
):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:

        response = client.get(
            f"/diagnostics/payments/{payment_id}",
            headers=headers
        )

        response.raise_for_status()
        diagnostics = response.json()

        payment = diagnostics["payment"]

        if payment["status"] == expected_status:

            if expected_webhook is None:
                return diagnostics

            if any(
                event["event_type"] == expected_webhook
                and event["status"] == "DELIVERED"
                for event in diagnostics["webhooks"]
            ):
                return diagnostics

        time.sleep(1)

    raise AssertionError(
        f"Timed out waiting for payment {payment_id} "
        f"to reach {expected_status}"
    )

with httpx.Client(base_url=BASE_URL, timeout=10) as c:

    # Test 1: API health

    assert c.get("/health").status_code == 200
    print("PASS: API health")


    # Test 2: Unauthorized access

    assert c.post("/payments", json={}).status_code == 401
    print("PASS: Unauthorized access rejected")


    # Test 3: OAuth authentication

    def token(bank, secret):

        r = c.post(
            "/oauth/token",
            data={
                "grant_type": "client_credentials",
                "client_id": bank,
                "client_secret": os.environ[secret]
            }
        )

        r.raise_for_status()

        return {
            "Authorization": "Bearer " + r.json()["access_token"]
        }


    a = token("bank-a", "OAUTH_CLIENT_SECRET")
    b = token("bank-b", "OAUTH_CLIENT_SECRET_B")

    print("PASS: OAuth authentication")


    # Test 4: Payment creation

    recipient = "smoke-test-" + str(uuid.uuid4())

    h = {
        **a,
        "Idempotency-Key": str(uuid.uuid4())
    }

    data = {
        "amount": "12.00",
        "currency": "USD",
        "recipient_id": recipient
    }

    r = c.post("/payments", headers=h, json=data)

    assert r.status_code == 201, r.text

    pid = r.json()["payment_id"]

    print("PASS: Payment creation")


    # Test 5: Idempotency

    r = c.post("/payments", headers=h, json=data)

    assert r.status_code in (200, 201), r.text
    assert r.json()["payment_id"] == pid

    print("PASS: Idempotency")


    # Test 6: Idempotency conflict

    r = c.post(
        "/payments",
        headers=h,
        json={**data, "amount": "13.00"}
    )

    assert r.status_code == 409, r.text

    print("PASS: Idempotency conflict")


    # Test 7: Payment tenant isolation

    r = c.get(f"/payments/{pid}", headers=b)

    assert r.status_code == 404, r.text

    print("PASS: Payment tenant isolation")


    # Test 8: Authorized payment retrieval

    r = c.get(f"/payments/{pid}", headers=a)

    assert r.status_code == 200, r.text
    assert r.json()["payment_id"] == pid

    print("PASS: Authorized payment retrieval")


    # Test 9: Transaction diagnostics

    r = c.get(
        f"/diagnostics/payments/{pid}",
        headers=a
    )

    assert r.status_code == 200, r.text

    diagnostics = r.json()

    assert diagnostics["payment"]["payment_id"] == pid
    assert diagnostics["payment"]["tenant"] == "bank-a"
    assert "status" in diagnostics["payment"]
    assert "processing_attempts" in diagnostics["payment"]
    assert isinstance(diagnostics["webhooks"], list)

    print("PASS: Transaction diagnostics")


    # Test 10: Diagnostics tenant isolation

    r = c.get(
        f"/diagnostics/payments/{pid}",
        headers=b
    )

    assert r.status_code == 404, r.text

    print("PASS: Diagnostics tenant isolation")


    # Test 11: Authorized payment search

    r = c.get(
        "/diagnostics/payments",
        headers=a,
        params={"recipient_id": recipient}
    )

    assert r.status_code == 200, r.text

    payments = r.json()["payments"]

    assert len(payments) == 1
    assert payments[0]["payment_id"] == pid

    print("PASS: Authorized payment search")


    # Test 12: Payment search tenant isolation

    r = c.get(
        "/diagnostics/payments",
        headers=b,
        params={"recipient_id": recipient}
    )

    assert r.status_code == 200, r.text
    assert len(r.json()["payments"]) == 0

    print("PASS: Payment search tenant isolation")


    # Test 13: Successful payment failure fields

    diagnostics = wait_for_diagnostics(
        c, pid, a, "COMPLETED"
    )

    payment = diagnostics["payment"]

    assert payment["recipient_id"] == recipient
    assert payment["failure_code"] is None
    assert payment["failure_reason"] is None

    print("PASS: Successful payment failure fields")


    # Test 14: Invalid recipient payment

    r = c.post(
        "/payments",
        headers={
            **a,
            "Idempotency-Key": str(uuid.uuid4())
        },
        json={
            "amount": "25.00",
            "currency": "USD",
            "recipient_id": "invalid-recipient"
        }
    )

    assert r.status_code == 201, r.text

    failed_pid = r.json()["payment_id"]

    diagnostics = wait_for_diagnostics(
        c, failed_pid, a, "FAILED"
    )

    print("PASS: Invalid recipient payment failed")


    # Test 15: Recorded failure diagnostics

    payment = diagnostics["payment"]

    assert payment["recipient_id"] == "invalid-recipient"
    assert payment["failure_code"] == "INVALID_RECIPIENT"
    assert payment["failure_reason"] == (
        "The specified recipient is invalid."
    )

    print("PASS: Recorded failure diagnostics")


    # Test 16: Failure webhook delivery

    diagnostics = wait_for_diagnostics(
        c,
        failed_pid,
        a,
        "FAILED",
        expected_webhook="payment.failed"
    )

    print("PASS: Failure webhook delivered")


    # Test 17: Failed payment tenant isolation

    r = c.get(
        f"/diagnostics/payments/{failed_pid}",
        headers=b
    )

    assert r.status_code == 404, r.text

    print("PASS: Failed payment tenant isolation")


    print("\nPASS: All 17 API smoke tests")
    print(f"Failed test payment ID: {failed_pid}")
