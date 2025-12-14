# orchestrator/main.py

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any, Dict
from pathlib import Path
import json

from .gsp_client import GspClient

app = FastAPI(title="GSTR1 Orchestrator")

gsp_client = GspClient()


class Gstr1OrchestrationRequest(BaseModel):
    gstin: str
    ret_period: str
    pan: str
    retsave_payload: Dict[str, Any]
    retfile_payload: Dict[str, Any]

@app.get("/orchestrator/otp/debug")
def debug_otp():
    """
    For now, always returns the sandbox OTP used by the orchestrator.
    Later this could fetch from DB / cache / UI etc.
    """
    return {"otp": "575757"}

@app.post("/orchestrator/gstr1/file")
async def orchestrate_gstr1_filing(req: Gstr1OrchestrationRequest):
    """
    Single-shot orchestration for GSTR1 filing.

    Steps:
      1. Request OTP + txn from mock GSP
      2. Exchange OTP for auth token
      3. Save invoices via /gstr1/retsave
      4. Fetch summary via /gstr1/retsum, write a summary report file
      5. File return via /gstr1/retfile, get ARN

    Returns: everything caller needs (txn, summary, ARN, summary-file-path)
    """

    try:
        # 1. /authentication/otprequest
        otpreq = await gsp_client.otprequest()
        txn = otpreq["txn"]
        debug_otp = otpreq.get("debug_otp", "575757")

        # 2. /authentication/authtoken (using sandbox OTP)
        auth = await gsp_client.authtoken(txn=txn, otp=debug_otp)

        # (We get auth_token, refresh_token, token_expiry, but mock server
        #  doesn't enforce it yet – still good to keep for future.)

        # 3. /gstr1/retsave – upload invoices
        retsave_result = await gsp_client.gstr1_retsave(
            txn=txn,
            gstin=req.gstin,
            ret_period=req.ret_period,
            payload=req.retsave_payload,
        )

        # 4. /gstr1/retsum – freeze + prepare summary report
        retsum = await gsp_client.gstr1_retsum(
            txn=txn,
            gstin=req.gstin,
            retperiod=req.ret_period,
            smrytyp="S",
        )

        # Build a simple human-readable summary
        summary_text = _build_summary_report_text(req, retsum)

        # Write to file (e.g., ./gstr1-summaries/summary-<txn>.txt)
        summary_dir = Path("gstr1-summaries")
        summary_dir.mkdir(exist_ok=True)
        summary_path = summary_dir / f"summary-{txn}.txt"
        summary_path.write_text(summary_text, encoding="utf-8")

        # 5. /gstr1/retfile – actual filing
        filing = await gsp_client.gstr1_retfile(
            txn=txn,
            gstin=req.gstin,
            ret_period=req.ret_period,
            pan=req.pan,
            payload=req.retfile_payload,
        )

        return {
            "txn": txn,
            "auth": auth,
            "retsave_result": retsave_result,
            "summary": retsum,
            "summary_report_file": str(summary_path),
            "filing_result": filing,  # contains ARN, ack_dt etc.
        }

    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


def _build_summary_report_text(
    req: Gstr1OrchestrationRequest, retsum: Dict[str, Any]
) -> str:
    """
    Very simple text report based on the /gstr1/retsum mock response.
    Later we can make this pretty (CSV, PDF, etc.)
    """
    lines = []
    lines.append(f"GSTR1 SUMMARY REPORT")
    lines.append(f"GSTIN      : {req.gstin}")
    lines.append(f"Period     : {req.ret_period}")
    lines.append("")
    lines.append(f"Status     : {retsum.get('status')}")
    lines.append(f"Total Saves: {retsum.get('total_saved_for_period')}")
    lines.append(f"Sections   : {retsum.get('total_sections')}")
    lines.append(f"Records    : {retsum.get('total_records')}")
    lines.append("")
    lines.append("Section-wise counts:")
    section_counts = retsum.get("section_counts", {})
    if section_counts:
        for sec, count in section_counts.items():
            lines.append(f"  - {sec}: {count}")
    else:
        lines.append("  (no sections)")

    lines.append("")
    lines.append("Raw summary JSON:")
    lines.append(json.dumps(retsum, indent=2))

    return "\n".join(lines)
