from pydantic import BaseModel
from typing import Dict
from datetime import datetime, timedelta
import uuid

# In-memory store: key = txn
sessions: Dict[str, dict] = {}


class RetfileRequest(BaseModel):
    content: str  # for now we accept plain string, no encryption


def generate_txn() -> str:
    return uuid.uuid4().hex


def generate_token() -> str:
    return "tok_" + uuid.uuid4().hex[:16]


def generate_arn() -> str:
    # Fake but realistic-looking ARN
    return "AA" + datetime.now().strftime("%d%m%y") + uuid.uuid4().hex[:6].upper()
