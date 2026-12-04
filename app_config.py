import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = Path(
    os.getenv("APP_DATA_DIR", str(BASE_DIR))
)

DATA_DIR.mkdir(parents=True, exist_ok=True)

PAYMENTS_DB_PATH = DATA_DIR / "payments.db"
RECEIVER_DB_PATH = DATA_DIR / "receiver.db"
API_LOG_PATH = DATA_DIR / "api_requests.jsonl"
VECTOR_DB_PATH = DATA_DIR / "vector_db"