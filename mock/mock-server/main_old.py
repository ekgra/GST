# from fastapi import FastAPI, Header, HTTPException, Query
# from pydantic import BaseModel
# from typing import Optional, Dict
# from datetime import datetime, timedelta
# import uuid

# app = FastAPI(title="Mock GST GSP APIs")

# # In-memory store
# sessions: Dict[str, dict] = {}   # key = txn


# class RetfileRequest(BaseModel):
#     content: str  # for now we accept plain string, no encryption


# def generate_txn() -> str:
#     return uuid.uuid4().hex


# def generate_token() -> str:
#     return "tok_" + uuid.uuid4().hex[:16]


# def generate_arn() -> str:
#     # Fake but realistic-looking ARN
#     return "AA" + datetime.now().strftime("%d%m%y") + uuid.uuid4().hex[:6].upper()


# # 1) /authentication/otprequest
# @app.get("/authentication/otprequest")
# def otprequest(
#     email: str = Query(...),
#     gst_username: str = Header(...),
#     state_cd: str = Header(...),
#     ip_address: str = Header(...),
#     client_id: str = Header(...),
#     client_secret: str = Header(...)
# ):
#     txn = generate_txn()
#     otp = "575757"  # fixed OTP for mock; could randomize

#     otp_valid_upto = datetime.utcnow() + timedelta(minutes=10)

#     sessions[txn] = {
#         "email": email,
#         "gst_username": gst_username,
#         "state_cd": state_cd,
#         "ip_address": ip_address,
#         "client_id": client_id,
#         "client_secret": client_secret,
#         "otp": otp,
#         "otp_valid_upto": otp_valid_upto,
#         "auth_token": None,
#         "refresh_token": None,
#         "token_expiry": None,
#         "evc_otp": None,
#         "evc_ref_no": None,
#         "logged_out": False,
#     }

#     return {
#         "txn": txn,
#         "otp_valid_upto": otp_valid_upto.isoformat(),
#         # sirf dev/testing ke liye:
#         "debug_otp": otp
#     }


# # 2) /authentication/authtoken
# @app.get("/authentication/authtoken")
# def authtoken(
#     email: str = Query(...),
#     otp: str = Query(...),
#     gst_username: str = Header(...),
#     state_cd: str = Header(...),
#     ip_address: str = Header(...),
#     txn: str = Header(...),
#     client_id: str = Header(...),
#     client_secret: str = Header(...)
# ):
#     session = sessions.get(txn)
#     if not session:
#         raise HTTPException(status_code=400, detail="Invalid txn")

#     if session.get("logged_out"):
#         raise HTTPException(status_code=400, detail="Session already logged out")

#     # basic sanity checks (for demo)
#     if session["email"] != email or \
#        session["gst_username"] != gst_username or \
#        session["state_cd"] != state_cd or \
#        session["client_id"] != client_id or \
#        session["client_secret"] != client_secret:
#         raise HTTPException(status_code=400, detail="Session mismatch")

#     if otp != session["otp"]:
#         raise HTTPException(status_code=401, detail="Invalid OTP")

#     if datetime.utcnow() > session["otp_valid_upto"]:
#         raise HTTPException(status_code=401, detail="OTP expired")

#     auth_token = generate_token()
#     refresh_token = generate_token()
#     token_expiry = datetime.utcnow() + timedelta(hours=6)

#     session["auth_token"] = auth_token
#     session["refresh_token"] = refresh_token
#     session["token_expiry"] = token_expiry

#     return {
#         "auth_token": auth_token,
#         "refresh_token": refresh_token,
#         "token_expiry": token_expiry.isoformat(),
#         "txn": txn
#     }


# # 3) /authentication/otpforevc
# @app.get("/authentication/otpforevc")
# def otpforevc(
#     email: str = Query(...),
#     gstin: str = Query(...),
#     pan: str = Query(...),
#     form_type: str = Query(...),
#     gst_username: str = Header(...),
#     state_cd: str = Header(...),
#     ip_address: str = Header(...),
#     txn: str = Header(...),
#     client_id: str = Header(...),
#     client_secret: str = Header(...)
# ):
#     session = sessions.get(txn)
#     if not session:
#         raise HTTPException(status_code=400, detail="Invalid txn")

#     evc_otp = "999999"
#     evc_ref_no = "EVC-" + uuid.uuid4().hex[:8].upper()

#     session["evc_otp"] = evc_otp
#     session["evc_ref_no"] = evc_ref_no
#     session["form_type"] = form_type
#     session["gstin"] = gstin
#     session["pan"] = pan

#     return {
#         "evc_ref_no": evc_ref_no,
#         "otp_sent_to": "registered mobile/email (mock)",
#         "debug_evc_otp": evc_otp
#     }


# # 4) /gstr1/retfile
# @app.post("/gstr1/retfile")
# def gstr1_retfile(
#     email: str = Query(...),
#     pan: str = Query(...),
#     gstin: str = Query(...),
#     ret_period: str = Query(...),
#     gst_username: str = Header(...),
#     state_cd: str = Header(...),
#     ip_address: str = Header(...),
#     txn: str = Header(...),
#     client_id: str = Header(...),
#     client_secret: str = Header(...),
#     body: RetfileRequest = None
# ):
#     session = sessions.get(txn)
#     if not session:
#         raise HTTPException(status_code=400, detail="Invalid txn")

#     if session.get("logged_out"):
#         raise HTTPException(status_code=400, detail="Session logged out")

#     # For now, we don't enforce auth_token or encryption
#     # Just pretend filing succeeded
#     arn = generate_arn()
#     ack_dt = datetime.utcnow().isoformat()

#     # optional: store filing record
#     filings = session.setdefault("filings", [])
#     filings.append({
#         "arn": arn,
#         "ret_period": ret_period,
#         "gstin": gstin,
#         "pan": pan,
#         "content": body.content if body else None,
#         "ack_dt": ack_dt
#     })

#     return {
#         "status": "SUCCESS",
#         "arn": arn,
#         "ack_dt": ack_dt,
#         "message": "Mock GSTR1 filed successfully"
#     }


# # 5) /authentication/refreshtoken
# @app.get("/authentication/refreshtoken")
# def refreshtoken(
#     email: str = Query(...),
#     gst_username: str = Header(...),
#     state_cd: str = Header(...),
#     ip_address: str = Header(...),
#     txn: str = Header(...),
#     client_id: str = Header(...),
#     client_secret: str = Header(...)
# ):
#     session = sessions.get(txn)
#     if not session:
#         raise HTTPException(status_code=400, detail="Invalid txn")

#     if session.get("logged_out"):
#         raise HTTPException(status_code=400, detail="Session logged out")

#     new_auth_token = generate_token()
#     token_expiry = datetime.utcnow() + timedelta(hours=6)

#     session["auth_token"] = new_auth_token
#     session["token_expiry"] = token_expiry

#     return {
#         "new_auth_token": new_auth_token,
#         "token_expiry": token_expiry.isoformat(),
#         "txn": txn
#     }


# # 6) /authentication/logout
# @app.get("/authentication/logout")
# def logout(
#     email: str = Query(...),
#     gst_username: str = Header(...),
#     state_cd: str = Header(...),
#     ip_address: str = Header(...),
#     txn: str = Header(...),
#     client_id: str = Header(...),
#     client_secret: str = Header(...)
# ):
#     session = sessions.get(txn)
#     if not session:
#         raise HTTPException(status_code=400, detail="Invalid txn")

#     session["logged_out"] = True

#     return {
#         "logout_status": "SUCCESS",
#         "message": "Mock session logged out"
#     }
