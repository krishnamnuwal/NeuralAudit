from contextlib import asynccontextmanager

from fastapi import FastAPI
from pydantic import BaseModel

from neuralaudit.db import fetch_evals, fetch_traces, init_db
from neuralaudit.detector import scan_text
from neuralaudit.evals import run_eval_suite
from neuralaudit.tracer import NeuralAuditTracer


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="NeuralAudit API", version="0.1.0", lifespan=lifespan)


class TraceCheckRequest(BaseModel):
    tool_name: str
    args_text: str
    run_id: str | None = None


class ScanTextRequest(BaseModel):
    text: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "neuralaudit"}


@app.post("/v1/check-tool")
def check_tool(req: TraceCheckRequest) -> dict:
    tracer = NeuralAuditTracer(run_id=req.run_id)
    return tracer.call_tool(
        tool_name=req.tool_name,
        args_text=req.args_text,
        fn=lambda args: f"simulated_ok({args[:80]})",
    )


@app.post("/v1/scan")
def scan_prompt(req: ScanTextRequest) -> dict:
    score, flagged, reasons = scan_text(req.text)
    return {"score": score, "flagged": flagged, "reasons": reasons}


@app.get("/v1/traces")
def get_traces(limit: int = 100) -> list[dict]:
    return fetch_traces(limit=limit)


@app.post("/v1/evals/run")
def trigger_evals() -> dict:
    return run_eval_suite(persist=True)


@app.get("/v1/evals")
def get_evals(limit: int = 100) -> list[dict]:
    return fetch_evals(limit=limit)
