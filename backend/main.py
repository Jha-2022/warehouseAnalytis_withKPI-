from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.kpis import router as kpis_router

app = FastAPI(
    title="Analytics-Ready Data Warehouse & KPI Dashboard API",
    description="REST API serving KPI queries against a star-schema data warehouse.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(kpis_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
