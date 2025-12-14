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
  "txn": "000300569e124e60a221a049aca5c633",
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

000300569e124e60a221a049aca5c633

############################################
# ASSUMPTIONS (same as before)
############################################
# BASE_URL      = http://localhost:8000
# EMAIL         = dev@example.com
# GST_USERNAME  = GAURGSTUSER
# STATE_CD      = 06
# IP_ADDRESS    = 127.0.0.1
# CLIENT_ID     = dummy-client
# CLIENT_SECRET = dummy-secret
# TXN           = value returned from /authentication/otprequest
############################################


############################################
# 1) PUT /gstr1/retsave
# Save full GSTR1 payload (example JSON you sent)
############################################

curl -s -X PUT "http://localhost:8000/gstr1/retsave?email=dev@example.com" \
  -H "Content-Type: application/json" \
  -H "gstin: 27AHQPA7588L1ZJ" \
  -H "ret-period: 122016" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 000300569e124e60a221a049aca5c633" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" \
  -d '{
    "gstin": "27AHQPA7588L1ZJ",
    "fp": "122016",
    "gt": 3782969.01,
    "cur_gt": 3782969.01,
    "b2b": [
      {
        "ctin": "01AABCE2207R1Z5",
        "inv": [
          {
            "inum": "S008400",
            "idt": "24-11-2016",
            "val": 729248.16,
            "pos": "06",
            "rchrg": "N",
            "etin": "01AABCE5507R1C4",
            "inv_typ": "R",
            "diff_percent": 0.65,
            "itms": [
              {
                "num": 1,
                "itm_det": {
                  "rt": 5,
                  "txval": 10000,
                  "iamt": 325,
                  "csamt": 500
                }
              }
            ]
          }
        ]
      }
    ],
    "b2ba": [],
    "b2cl": [],
    "b2cla": [],
    "cdnr": [],
    "cdnra": [],
    "b2cs": [],
    "b2csa": [],
    "exp": [],
    "expa": [],
    "hsn": { "data": [] },
    "nil": { "inv": [] },
    "txpd": [],
    "txpda": [],
    "at": [],
    "ata": [],
    "doc_issue": { "doc_det": [] },
    "cdnur": [],
    "cdnura": []
  }' | jq

{
  "status": "SAVED",
  "save_id": "fbc867d8",
  "gstin": "27AHQPA7588L1ZJ",
  "ret_period": "122016",
  "message": "Mock GSTR1 data saved successfully"
}



############################################
# 2) GET /gstr1/retsum
# Get mock summary for that GSTIN + retperiod
############################################

curl -s -X GET "http://localhost:8000/gstr1/retsum?gstin=27AHQPA7588L1ZJ&retperiod=122016&email=dev@example.com&smrytyp=S" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 000300569e124e60a221a049aca5c633" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" | jq

{
  "gstin": "27AHQPA7588L1ZJ",
  "retperiod": "122016",
  "email": "dev@example.com",
  "smrytyp": "S",
  "status": "SUCCESS",
  "total_saved_for_period": 1,
  "total_sections": 11,
  "total_records": 1,
  "section_counts": {
    "b2b": 1,
    "b2ba": 0,
    "b2cl": 0,
    "b2cla": 0,
    "cdnr": 0,
    "cdnra": 0,
    "b2cs": 0,
    "b2csa": 0,
    "exp": 0,
    "expa": 0,
    "hsn": 0
  },
  "message": "Mock GSTR1 summary"
}


############################################
# 3) POST /gstr1/retfile
# File GSTR1 (using your 'sec_sum' example payload)
############################################

curl -s -X POST "http://localhost:8000/gstr1/retfile?email=dev@example.com&pan=ABCDE1234F" \
  -H "Content-Type: application/json" \
  -H "gstin: 05AVHPB7348G1ZP" \
  -H "ret-period: 042024" \
  -H "gst-username: GAURGSTUSER" \
  -H "state-cd: 06" \
  -H "ip-address: 127.0.0.1" \
  -H "txn: 000300569e124e60a221a049aca5c633" \
  -H "client-id: dummy-client" \
  -H "client-secret: dummy-secret" \
  -d '{
    "gstin": "05AVHPB7348G1ZP",
    "ret_period": "042024",
    "chksum": "0b194f5f9cfeb178a4d1440103641b81eb17728b9afd6691a3661aa9c3dd0f8d",
    "newSumFlag": true,
    "sec_sum": [
      {
        "sec_nm": "CDNRA",
        "chksum": "da88731791fdf49c66735228563c4bc798f0af67ba0d1a7089c94762e9f724a6",
        "ttl_rec": 8,
        "ttl_val": 122222153821.52,
        "ttl_igst": -0.86,
        "ttl_sgst": 11111111036.02,
        "ttl_cgst": 11111111036.02,
        "ttl_cess": 55555510860.78,
        "ttl_tax": -74530,
        "act_tax": -196528,
        "act_igst": -13371.73,
        "act_sgst": -37044.2,
        "act_cgst": -37044.2,
        "act_val": -108419,
        "act_cess": -71148,
        "sub_sections": [
          {
            "sec_nm": "CDNRA_4A",
            "chksum": "568b1d868a64fb0f22079968624ccf6b46e93579b092c2390ded564015099ede",
            "ttl_rec": 2,
            "ttl_val": -111111,
            "ttl_igst": 5740.73,
            "ttl_sgst": -212.93,
            "ttl_cgst": -212.93,
            "ttl_cess": -51111,
            "ttl_tax": 70865,
            "act_tax": 12340,
            "act_igst": 2340,
            "act_sgst": 340,
            "act_cgst": 234230,
            "act_val": 343430,
            "act_cess": 355550
          }
        ]
      }
    ]
  }' | jq 

{
  "status": "SUCCESS",
  "arn": "AA131225B4DD43",
  "ack_dt": "2025-12-13T16:18:24.952349",
  "gstin": "05AVHPB7348G1ZP",
  "ret_period": "042024",
  "message": "Mock GSTR1 filed successfully"
}


