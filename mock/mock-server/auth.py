from fastapi import APIRouter, Header, HTTPException, Query
from datetime import datetime, timedelta
import uuid

from .common import sessions, generate_txn, generate_token

router = APIRouter()


@router.get("/otprequest")
def otprequest(
    email: str = Query(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...)
):
    txn = generate_txn()
    otp = "575757"  # fixed OTP for mock; could randomize

    otp_valid_upto = datetime.utcnow() + timedelta(minutes=10)

    sessions[txn] = {
        "email": email,
        "gst_username": gst_username,
        "state_cd": state_cd,
        "ip_address": ip_address,
        "client_id": client_id,
        "client_secret": client_secret,
        "otp": otp,
        "otp_valid_upto": otp_valid_upto,
        "auth_token": None,
        "refresh_token": None,
        "token_expiry": None,
        "evc_otp": None,
        "evc_ref_no": None,
        "logged_out": False,
    }

    return {
        "txn": txn,
        "otp_valid_upto": otp_valid_upto.isoformat(),
        "debug_otp": otp,  # sirf dev/testing ke liye
    }


@router.get("/authtoken")
def authtoken(
    email: str = Query(...),
    otp: str = Query(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...)
):
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    if session.get("logged_out"):
        raise HTTPException(status_code=400, detail="Session already logged out")

    # basic sanity checks (for demo)
    if (
        session["email"] != email
        or session["gst_username"] != gst_username
        or session["state_cd"] != state_cd
        or session["client_id"] != client_id
        or session["client_secret"] != client_secret
    ):
        raise HTTPException(status_code=400, detail="Session mismatch")

    if otp != session["otp"]:
        raise HTTPException(status_code=401, detail="Invalid OTP")

    if datetime.utcnow() > session["otp_valid_upto"]:
        raise HTTPException(status_code=401, detail="OTP expired")

    auth_token = generate_token()
    refresh_token = generate_token()
    token_expiry = datetime.utcnow() + timedelta(hours=6)

    session["auth_token"] = auth_token
    session["refresh_token"] = refresh_token
    session["token_expiry"] = token_expiry

    return {
        "auth_token": auth_token,
        "refresh_token": refresh_token,
        "token_expiry": token_expiry.isoformat(),
        "txn": txn,
    }


@router.get("/otpforevc")
def otpforevc(
    email: str = Query(...),
    gstin: str = Query(...),
    pan: str = Query(...),
    form_type: str = Query(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...)
):
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    evc_otp = "999999"
    evc_ref_no = "EVC-" + uuid.uuid4().hex[:8].upper()

    session["evc_otp"] = evc_otp
    session["evc_ref_no"] = evc_ref_no
    session["form_type"] = form_type
    session["gstin"] = gstin
    session["pan"] = pan

    return {
        "evc_ref_no": evc_ref_no,
        "otp_sent_to": "registered mobile/email (mock)",
        "debug_evc_otp": evc_otp,
    }


@router.get("/refreshtoken")
def refreshtoken(
    email: str = Query(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...)
):
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    if session.get("logged_out"):
        raise HTTPException(status_code=400, detail="Session logged out")

    new_auth_token = generate_token()
    token_expiry = datetime.utcnow() + timedelta(hours=6)

    session["auth_token"] = new_auth_token
    session["token_expiry"] = token_expiry

    return {
        "new_auth_token": new_auth_token,
        "token_expiry": token_expiry.isoformat(),
        "txn": txn,
    }


@router.get("/logout")
def logout(
    email: str = Query(...),
    gst_username: str = Header(...),
    state_cd: str = Header(...),
    ip_address: str = Header(...),
    txn: str = Header(...),
    client_id: str = Header(...),
    client_secret: str = Header(...)
):
    session = sessions.get(txn)
    if not session:
        raise HTTPException(status_code=400, detail="Invalid txn")

    session["logged_out"] = True

    return {
        "logout_status": "SUCCESS",
        "message": "Mock session logged out",
    }
