############################################
# 1) /authentication/otprequest
# Get txn + OTP (debug_otp) for this session
############################################

curl -s -X GET "http://localhost:8000/authentication/otprequest?email=dev@example.com" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" | jq


{
  "txn": "6b8c218bc2594dc6a79dae62bbb34ecc",
  "otp_valid_upto": "2025-12-13T13:38:31.385917",
  "debug_otp": "575757"
}


############################################
# 2) /authentication/authtoken 
# Validate OTP using txn from above
############################################

curl -s -X GET "http://localhost:8000/authentication/authtoken?email=dev@example.com&otp=575757" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 6b8c218bc2594dc6a79dae62bbb34ecc" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" | jq

{
  "auth_token": "tok_1cd8f874d8064c9f",
  "refresh_token": "tok_ca9f6afeec3046ea",
  "token_expiry": "2025-12-13T19:30:38.156941",
  "txn": "6b8c218bc2594dc6a79dae62bbb34ecc"
}


############################################
# 3) /authentication/otpforevc 
# Trigger EVC OTP for GSTR-1 filing
############################################

curl -s -X GET "http://localhost:8000/authentication/otpforevc?email=dev@example.com&gstin=06ABCDE1234F1Z1&pan=ABCDE1234F&form_type=GSTR1" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 6b8c218bc2594dc6a79dae62bbb34ecc" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" | jq

{
  "evc_ref_no": "EVC-8DFA3FCC",
  "otp_sent_to": "registered mobile/email (mock)",
  "debug_evc_otp": "999999"
}



############################################
# 4) /gstr1/retfile 
# File mock GSTR-1 (gets ARN)
############################################

curl -s -X POST "http://localhost:8000/gstr1/retfile?email=dev@example.com&pan=ABCDE1234F&gstin=06ABCDE1234F1Z1&ret_period=112025" \
  -H "Content-Type: application/json" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 6b8c218bc2594dc6a79dae62bbb34ecc" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" \
  -d '{ 
        "content": "{ \"dummy\": \"mock gstr1 json data\" }" 
      }' | jq

{
  "status": "SUCCESS",
  "arn": "AA131225EA5930",
  "ack_dt": "2025-12-13T13:42:56.601881",
  "message": "Mock GSTR1 filed successfully"
}


############################################
# 5) /authentication/refreshtoken 
# (Optional) Simulate refresh of auth token
############################################

curl -s -X GET "http://localhost:8000/authentication/refreshtoken?email=dev@example.com" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 6b8c218bc2594dc6a79dae62bbb34ecc" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" | jq

{
  "new_auth_token": "tok_a9f0c86ce8ee4ab8",
  "token_expiry": "2025-12-13T19:44:44.051591",
  "txn": "6b8c218bc2594dc6a79dae62bbb34ecc"
}


############################################
# 6) /authentication/logout
# End the GSTN session safely
############################################

curl -s -X GET "http://localhost:8000/authentication/logout?email=dev@example.com" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 6b8c218bc2594dc6a79dae62bbb34ecc" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" | jq

{
  "logout_status": "SUCCESS",
  "message": "Mock session logged out"
}

