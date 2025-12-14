# orchestrator/schemas/gstr1.py

from typing import Any, Dict, Optional
from pydantic import BaseModel


class Gstr1OrchestrationRequest(BaseModel):
    gstin: str
    ret_period: str
    pan: str
    retsave_payload: Dict[str, Any]
    retfile_payload: Dict[str, Any]


class AuthInfo(BaseModel):
    auth_token: str
    refresh_token: str
    token_expiry: str
    txn: str


class OrchestrationResult(BaseModel):
    txn: str
    auth: Dict[str, Any]           # keeping it flexible (mock structure)
    retsave_result: Dict[str, Any]
    summary: Dict[str, Any]
    summary_report_file: str
    filing_result: Dict[str, Any]
