# orchestrator/app.py

from fastapi import FastAPI

from routers.gstr1_orchestrator import router as gstr1_router

app = FastAPI(title="GSTR1 Orchestrator (modular)")

app.include_router(gstr1_router)
