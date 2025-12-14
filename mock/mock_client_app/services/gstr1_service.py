# orchestrator/services/gstr1_service.py

from typing import Dict, Any

from clients.gsp_client import GspClient
from core.config import Settings
from schemas.gstr1 import (
    Gstr1OrchestrationRequest,
    OrchestrationResult,
)
from utils.summary_report import (
    build_summary_report_text,
    write_summary_file,
)


async def orchestrate_gstr1_filing(
    req: Gstr1OrchestrationRequest,
    client: GspClient,
    settings: Settings,
) -> OrchestrationResult:
    """
    Ye function FastAPI se independent hai.
    Controllers isko call karte hain.
    """

    # 1. OTP + txn
    otpreq = await client.otprequest()
    txn = otpreq["txn"]
    otp = otpreq.get("debug_otp", "575757")  # sandbox shortcut

    # 2. authtoken
    auth = await client.authtoken(txn=txn, otp=otp)

    # 3. retsave
    retsave_result = await client.gstr1_retsave(
        txn=txn,
        gstin=req.gstin,
        ret_period=req.ret_period,
        payload=req.retsave_payload,
    )

    # 4. retsum + write report
    retsum = await client.gstr1_retsum(
        txn=txn, gstin=req.gstin, retperiod=req.ret_period, smrytyp="S"
    )
    summary_text = build_summary_report_text(req, retsum)
    summary_file_path = write_summary_file(settings, txn, summary_text)

    # 5. retfile
    filing = await client.gstr1_retfile(
        txn=txn,
        gstin=req.gstin,
        ret_period=req.ret_period,
        pan=req.pan,
        payload=req.retfile_payload,
    )

    return OrchestrationResult(
        txn=txn,
        auth=auth,
        retsave_result=retsave_result,
        summary=retsum,
        summary_report_file=summary_file_path,
        filing_result=filing,
    )
