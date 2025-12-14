# orchestrator/routers/gstr1_orchestrator.py

from fastapi import APIRouter, Depends, HTTPException

from core.config import Settings, get_settings
from clients.gsp_client import GspClient
from schemas.gstr1 import (
    Gstr1OrchestrationRequest,
    OrchestrationResult,
)
from services.gstr1_service import orchestrate_gstr1_filing

router = APIRouter(prefix="/orchestrator/gstr1", tags=["gstr1-orchestrator"])


def get_gsp_client(settings: Settings = Depends(get_settings)) -> GspClient:
    # DI-friendly: tests me isko override kar sakte ho
    return GspClient(settings=settings)


@router.get("/otp/debug")
def debug_otp():
    """
    Simple helper – sandbox OTP.
    Real world me ye nahi hoga obviously.
    """
    return {"otp": "575757"}


@router.post("/file", response_model=OrchestrationResult)
async def file_gstr1(
    req: Gstr1OrchestrationRequest,
    settings: Settings = Depends(get_settings),
    gsp_client: GspClient = Depends(get_gsp_client),
):
    try:
        result = await orchestrate_gstr1_filing(
            req=req, client=gsp_client, settings=settings
        )
        return result
    except Exception as exc:
        # yahan proper logging + custom error mapping kar sakte ho
        raise HTTPException(status_code=502, detail=str(exc))
