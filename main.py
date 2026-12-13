import os, json, time, uuid, hashlib, hmac, threading
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
import jwt
from fastapi import FastAPI, Header, HTTPException, Depends, Request, Form
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from pydantic import BaseModel, Field
from typing import Literal
from diagnostics_repository import get_payment_diagnostics
from database import init_db
from diagnostics_repository import search_payments
from payment_repository import (
    create_payment,
    get_payment as fetch_payment,
    IdempotencyConflict
)

app = FastAPI(title='API Diagnostics Copilot', version='1.0.2')
init_db()
KEY = os.environ['PAYMENTS_API_KEY']
SECRET = os.environ['JWT_SECRET']
CLIENT_SECRET = os.environ['OAUTH_CLIENT_SECRET']
from app_config import API_LOG_PATH
LOG = API_LOG_PATH
lock = threading.Lock()
bearer = OAuth2PasswordBearer(tokenUrl='/oauth/token', auto_error=False)
api_key = APIKeyHeader(name='X-API-Key', auto_error=False)

def now(): return datetime.now(timezone.utc).isoformat()

def principal(token=Depends(bearer), key=Depends(api_key)):
    if token:
        try:
            claims = jwt.decode(token, SECRET, algorithms=['HS256'], audience='payments-api', issuer='local-copilot', options={'require':['exp','sub','tenant','scope']})
            return claims
        except jwt.InvalidTokenError:
            raise HTTPException(401, 'Invalid or expired token')
    if key and hmac.compare_digest(key, KEY):
        return {'tenant':'bank-a','scope':'payments:read payments:write diagnostics:read'}
    raise HTTPException(401, 'Authentication required')

def require(scope):
    def check(request: Request, p=Depends(principal)):
        request.state.tenant = p['tenant']
        if scope not in p['scope'].split(): raise HTTPException(403, 'Insufficient scope')
        return p
    return check

@app.middleware('http')
async def trace(request, call_next):
    rid = str(uuid.uuid4()); request.state.request_id = rid
    start = time.monotonic(); status = 500
    try:
        response = await call_next(request); status = response.status_code
        response.headers['X-Request-ID'] = rid
        return response
    finally:
        record = {'timestamp':now(),'request_id':rid,'tenant':getattr(request.state,'tenant',None),'method':request.method,'path':request.url.path,'status':status,'duration_ms':round((time.monotonic()-start)*1000,2)}
        with lock, LOG.open('a') as f: f.write(json.dumps(record)+'\n')

@app.get('/health')
def health(): return {'status':'ok'}

@app.post('/oauth/token')
def token(grant_type: str=Form(...), client_id: str=Form(...), client_secret: str=Form(...), scope: str=Form('payments:read payments:write diagnostics:read')):
    if grant_type != 'client_credentials': raise HTTPException(400,'Unsupported grant type')
    if client_id not in ('bank-a','bank-b') or not hmac.compare_digest(client_secret, CLIENT_SECRET if client_id=='bank-a' else os.environ['OAUTH_CLIENT_SECRET_B']): raise HTTPException(401,'Invalid client')
    if not set(scope.split()) <= {'payments:read','payments:write','diagnostics:read'}: raise HTTPException(400,'Invalid scope')
    t=int(time.time()); claims={'sub':client_id,'tenant':client_id,'scope':scope,'iat':t,'exp':t+900,'iss':'local-copilot','aud':'payments-api'}
    return {'access_token':jwt.encode(claims,SECRET,algorithm='HS256'),'token_type':'bearer','expires_in':900,'scope':scope}

class Payment(BaseModel):
    amount: Decimal = Field(gt=0,max_digits=12,decimal_places=2)
    currency: Literal['USD','GBP','EUR','CAD']
    recipient_id: str = Field(min_length=1,max_length=100)


@app.post('/payments', status_code=201)
def create(
    payment: Payment,
    idempotency_key: str = Header(..., min_length=1, max_length=128),
    simulate_timeout: bool = False,
    p=Depends(require('payments:write'))
):
    tenant = p['tenant']

    digest = hashlib.sha256(
        payment.model_dump_json().encode()
    ).hexdigest()

    try:
        result = create_payment(
            tenant=tenant,
            idempotency_key=idempotency_key,
            request_hash=digest,
            payment=payment.model_dump(mode='json')
        )

    except IdempotencyConflict as e:
        raise HTTPException(409, str(e))

    if simulate_timeout:
        time.sleep(3)

    return result



@app.get('/payments/{payment_id}')
def get_payment(
    payment_id: str,
    p=Depends(require('payments:read'))
):
    result = fetch_payment(
        tenant=p['tenant'],
        payment_id=payment_id
    )

    if result is None:
        raise HTTPException(404, 'Payment not found')

    return result



@app.get("/diagnostics/payments/{payment_id}")
def payment_diagnostics(
    payment_id: str,
    p=Depends(require("diagnostics:read"))
):

    result = get_payment_diagnostics(
        tenant=p["tenant"],
        payment_id=payment_id
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return result

@app.get("/diagnostics/payments")
def find_payments(
    status: str | None = None,
    webhook_status: str | None = None,
    amount: float | None = None,
    currency: str | None = None,
    recipient_id: str | None = None,
    created_after: str | None = None,
    min_webhook_attempts: int | None = None,
    limit: int = 10,
    p=Depends(require("diagnostics:read"))
):
    results = search_payments(
        tenant=p["tenant"],
        status=status,
        webhook_status=webhook_status,
        amount=amount,
        currency=currency,
        recipient_id=recipient_id,
        created_after=created_after,
        min_webhook_attempts=min_webhook_attempts,
        limit=limit
    )

    return {
        "count": len(results),
        "payments": results
    }