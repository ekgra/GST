# GST mocks

## GST Mock Server
```
uvicorn mock-gsp.main:app --reload
```

## GST Mock Client
```
uvicorn mock-client-app.main:app --reload --port 8001
```

### Mock GSTR-1 filing request

```
curl -s -X POST "http://localhost:8001/orchestrator/gstr1/file" \
  -H "Content-Type: application/json" \
  -d '{
    "gstin": "27AHQPA7588L1ZJ",
    "ret_period": "122016",
    "pan": "ABCDE1234F",

    "retsave_payload": {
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
    },

    "retfile_payload": {
      "gstin": "27AHQPA7588L1ZJ",
      "ret_period": "122016",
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
    }
  }' | jq
```
