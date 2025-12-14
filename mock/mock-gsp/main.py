from fastapi import FastAPI

from .auth import router as auth_router
from .gstr1 import router as gstr1_router

app = FastAPI(title="Mock GST GSP APIs (Modular)")

# auth endpoints → /authentication/...
app.include_router(auth_router, prefix="/authentication", tags=["authentication"])

# gstr1 endpoints → /gstr1/...
app.include_router(gstr1_router, prefix="/gstr1", tags=["gstr1"])
