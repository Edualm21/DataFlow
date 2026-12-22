import logging

from fastapi import FastAPI

from src.adapters.api.middleware import LoggingMiddleware
from src.adapters.api.routes.batch_routes import router as batch_router
from src.adapters.api.routes.file_routes import router as file_router
from src.adapters.api.routes.job_routes import router as job_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

app = FastAPI(
    title="DataFlow — Processador de Arquivos",
    description="API para upload, validação, conversão e consulta de arquivos (CSV, JSON, XLSX)",
    version="0.1.0",
)

app.add_middleware(LoggingMiddleware)

app.include_router(file_router)
app.include_router(job_router)
app.include_router(batch_router)


@app.get("/health", tags=["Health"])
async def health_check() -> dict:
    return {"status": "ok"}
