from fastapi import APIRouter, Header, HTTPException, Query, Body
from datetime import datetime
import uuid

from .common import sessions, RetfileRequest, generate_arn

router = APIRouter()

# --------- 1) SAVE GSTR1 DATA ---------
@router.put("/retsave")
def gstr1_retsave(
    email: str = Query(...),
    gstin: str = Header(...),
    ret_period: str = Header(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...),
    payload: dict = Body(...)
):
    """
    Mock for PUT /gstr1/retsave
    Saves entire GSTR1 JSON payload in the session under this txn.
    """
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    if session.get("logged_out"):
        raise HTTPException(status_code=400, detail="Session logged out")

    save_id = uuid.uuid4().hex[:8]
    saved_returns = session.setdefault("gstr1_saved", [])
    saved_returns.append(
        {
            "save_id": save_id,
            "email": email,
            "gstin": gstin,
            "ret_period": ret_period,
            "saved_at": datetime.utcnow().isoformat(),
            "data": payload,
        }
    )

    return {
        "status": "SAVED",
        "save_id": save_id,
        "gstin": gstin,
        "ret_period": ret_period,
        "message": "Mock GSTR1 data saved successfully",
    }


# --------- 2) GET GSTR1 SUMMARY ---------
@router.get("/retsum")
def gstr1_retsum(
    gstin: str = Query(...),
    retperiod: str = Query(...),
    email: str = Query(...),
    smrytyp: str | None = Query(None),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...)
):
    """
    Mock for GET /gstr1/retsum
    Returns a simple computed summary based on last saved payload for this gstin+period.
    """
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    saved_returns = session.get("gstr1_saved", [])
    matching = [
        item
        for item in saved_returns
        if item["gstin"] == gstin and item["ret_period"] == retperiod
    ]

    section_counts = {}
    total_sections = 0
    total_records = 0

    if matching:
        last_payload = matching[-1]["data"]

        # very simple mock “section count” summary
        for sec in [
            "b2b",
            "b2ba",
            "b2cl",
            "b2cla",
            "cdnr",
            "cdnra",
            "b2cs",
            "b2csa",
            "exp",
            "expa",
            "hsn",
        ]:
            value = last_payload.get(sec)
            if isinstance(value, list):
                section_counts[sec] = len(value)
            elif isinstance(value, dict) and "data" in value and isinstance(
                value["data"], list
            ):
                section_counts[sec] = len(value["data"])

        total_sections = len(section_counts)
        total_records = sum(section_counts.values())

    return {
        "gstin": gstin,
        "retperiod": retperiod,
        "email": email,
        "smrytyp": smrytyp or "S",  # Short by default
        "status": "SUCCESS",
        "total_saved_for_period": len(matching),
        "total_sections": total_sections,
        "total_records": total_records,
        "section_counts": section_counts,
        "message": "Mock GSTR1 summary",
    }


# --------- 3) FILE GSTR1 ---------
@router.post("/retfile")
def gstr1_retfile(
    email: str = Query(...),
    pan: str = Query(...),
    gstin: str = Header(...),
    ret_period: str = Header(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...),
    payload: dict = Body(...)
):
    """
    Mock for POST /gstr1/retfile
    In real GSTN this would send encrypted 'content'.
    Here we accept a rich JSON object (like your example with sec_sum).
    """
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    if session.get("logged_out"):
        raise HTTPException(status_code=400, detail="Session logged out")

    arn = generate_arn()
    ack_dt = datetime.utcnow().isoformat()

    filings = session.setdefault("gstr1_filings", [])
    filings.append(
        {
            "arn": arn,
            "email": email,
            "pan": pan,
            "gstin": gstin,
            "ret_period": ret_period,
            "filed_at": ack_dt,
            "payload": payload,
        }
    )

    return {
        "status": "SUCCESS",
        "arn": arn,
        "ack_dt": ack_dt,
        "gstin": gstin,
        "ret_period": ret_period,
        "message": "Mock GSTR1 filed successfully",
    }
