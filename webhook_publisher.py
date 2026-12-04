import os, json, uuid, hmac, hashlib, httpx
# Manual demo only: no automatic payment event generation or retry queue yet.
event={'event_id':str(uuid.uuid4()),'type':'payment.updated','payment_id':'demo','status':'COMPLETED'}
raw=json.dumps(event).encode()
sig=hmac.new(os.environ['WEBHOOK_SECRET'].encode(),raw,hashlib.sha256).hexdigest()
for _ in range(2):
    r=httpx.post('http://127.0.0.1:8001/webhooks/payments',content=raw,headers={'X-Signature':sig,'Content-Type':'application/json'},timeout=5)
    print(r.status_code,r.text)
