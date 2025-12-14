# orchestrator/gsp_client.py

from typing import Any, Dict, Optional
import httpx


class GspClient:
    """
    Thin HTTP client for talking to the mock GSP server.
    Handles auth + GSTR1 endpoints.
    """

    def __init__(
        self,
        base_url: str = "http://localhost:8000",
        email: str = "dev@example.com",
        gst_username: str = "GAURGSTUSER",
        state_cd: str = "06",
        ip_address: str = "127.0.0.1",
        client_id: str = "dummy-client",
        client_secret: str = "dummy-secret",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.email = email
        self.gst_username = gst_username
        self.state_cd = state_cd
        self.ip_address = ip_address
        self.client_id = client_id
        self.client_secret = client_secret

    # ---------- common helpers ----------

    def _common_headers(self, extra: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        headers = {
            "gst-username": self.gst_username,
            "state-cd": self.state_cd,
            "ip-address": self.ip_address,
            "client-id": self.client_id,
            "client-secret": self.client_secret,
        }
        if extra:
            headers.update(extra)
        return headers

    # ---------- AUTH FLOW ----------

    async def otprequest(self) -> Dict[str, Any]:
        """
        /authentication/otprequest → returns txn + debug_otp
        """
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.get(
                "/authentication/otprequest",
                params={"email": self.email},
                headers=self._common_headers(),
            )
            resp.raise_for_status()
            return resp.json()

    async def authtoken(self, txn: str, otp: str) -> Dict[str, Any]:
        """
        /authentication/authtoken → validates OTP, returns auth_token, refresh_token, etc.
        """
        async with httpx.AsyncClient(base_url=self.base_url) as client:
            resp = await client.get(
                "/authentication/authtoken",
                params={
                    "email": self.email,
                    "otp": otp,
                },
                headers=self._common_headers(
                    {
                        "txn": txn,
                    }
                ),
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
                params={"email": self.email},
                headers=self._common_headers(
                    {
                        "gstin": gstin,
                        "ret-period": ret_period,
                        "txn": txn,
                    }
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
                    "email": self.email,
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
                    "email": self.email,
                    "pan": pan,
                },
                headers=self._common_headers(
                    {
                        "gstin": gstin,
                        "ret-period": ret_period,
                        "txn": txn,
                    }
                ),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()
