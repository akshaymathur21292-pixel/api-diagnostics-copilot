import os, uuid, httpx, time
key=str(uuid.uuid4())
for attempt in range(3):
    try:
        r=httpx.post('http://127.0.0.1:8000/payments',params={'simulate_timeout':attempt==0},headers={'X-API-Key':os.environ['PAYMENTS_API_KEY'],'Idempotency-Key':key},json={'amount':'10.00','currency':'USD','recipient_id':'demo'},timeout=1)
        r.raise_for_status(); print(r.json()); break
    except (httpx.TimeoutException,httpx.NetworkError) as exc:
        print(type(exc).__name__)
        if attempt==2: raise
        time.sleep(2**attempt)
