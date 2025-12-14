# orchestrator/clients/gsp_client.py

from typing import Any, Dict, Optional
import httpx

from core.config import Settings


class GspClient:
    """
    Client responsible only for talking to the mock GSP server.
    Koi business logic nahi, sirf HTTP calls.
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = settings.GSP_BASE_URL.unicode_string()

    # ---------- internal helpers ----------

    def _common_headers(self, extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        s = self.settings
        headers: Dict[str, str] = {
            "gst-username": s.GST_USERNAME,
            "state-cd": s.GST_STATE_CD,
            "ip-address": s.GST_IP_ADDRESS,
            "client-id": s.GST_CLIENT_ID,
            "client-secret": s.GST_CLIENT_SECRET,
        }
        if extra:
            headers.update(extra)
        return headers

    # ---------- AUTH ----------

    async def otprequest(self) -> Dict[str, Any]:
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.get(
                "/authentication/otprequest",
                params={"email": self.settings.GST_EMAIL},
                headers=self._common_headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def authtoken(self, txn: str, otp: str) -> Dict[str, Any]:
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.get(
                "/authentication/authtoken",
                params={
                    "email": self.settings.GST_EMAIL,
                    "otp": otp,
                },
                headers=self._common_headers({"txn": txn}),
            )
            resp.raise_for_status()
            return resp.json()

    # ---------- GSTR1 ENDPOINTS ----------

    async def gstr1_retsave(
        self, txn: str, gstin: str, ret_period: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.put(
                "/gstr1/retsave",
                params={"email": self.settings.GST_EMAIL},
                headers=self._common_headers(
                    {"gstin": gstin, "ret-period": ret_period, "txn": txn}
                ),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()

    async def gstr1_retsum(
        self, txn: str, gstin: str, retperiod: str, smrytyp: str = "S"
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.get(
                "/gstr1/retsum",
                params={
                    "gstin": gstin,
                    "retperiod": retperiod,
                    "email": self.settings.GST_EMAIL,
                    "smrytyp": smrytyp,
                },
                headers=self._common_headers({"txn": txn}),
            )
            resp.raise_for_status()
            return resp.json()

    async def gstr1_retfile(
        self,
        txn: str,
        gstin: str,
        ret_period: str,
        pan: str,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.post(
                "/gstr1/retfile",
                params={
                    "email": self.settings.GST_EMAIL,
                    "pan": pan,
                },
                headers=self._common_headers(
                    {"gstin": gstin, "ret-period": ret_period, "txn": txn}
                ),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()
