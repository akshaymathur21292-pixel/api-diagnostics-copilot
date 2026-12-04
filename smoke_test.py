import os
import uuid
import httpx


BASE_URL = "http://127.0.0.1:8000"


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


    print("\nPASS: All 12 API smoke tests")
