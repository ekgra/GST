from fastapi import APIRouter, Header, HTTPException, Query

from .common import sessions, RetfileRequest, generate_arn
from datetime import datetime

router = APIRouter()


@router.post("/retfile")
def gstr1_retfile(
    email: str = Query(...),
    pan: str = Query(...),
    gstin: str = Query(...),
    ret_period: str = Query(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...),
    body: RetfileRequest | None = None,
):
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    if session.get("logged_out"):
        raise HTTPException(status_code=400, detail="Session logged out")

    arn = generate_arn()
    ack_dt = datetime.utcnow().isoformat()

    filings = session.setdefault("filings", [])
    filings.append(
        {
            "arn": arn,
            "ret_period": ret_period,
            "gstin": gstin,
            "pan": pan,
            "content": body.content if body else None,
            "ack_dt": ack_dt,
        }
    )

    return {
        "status": "SUCCESS",
        "arn": arn,
        "ack_dt": ack_dt,
        "message": "Mock GSTR1 filed successfully",
    }
