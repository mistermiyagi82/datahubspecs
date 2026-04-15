import asyncio
import json
import shutil
import tempfile
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Query, Request, UploadFile
from fastapi.responses import JSONResponse, StreamingResponse

from app.engine.pipeline import PipelineRunner
from app.engine.registry import CheckRegistry
from app.models.check_config import CheckConfig
from app.models.file_context import FileContext
from app.models.report import ValidationReport

router = APIRouter(prefix="/v1", tags=["validation"])

# In-memory stores (no database yet)
_reports: dict[str, ValidationReport | None] = {}
_contexts: dict[str, tuple[FileContext, CheckConfig]] = {}


def _get_registry(request: Request) -> CheckRegistry:
    return request.app.state.registry


@router.post("/validate")
async def validate(
    request: Request,
    file: UploadFile = File(...),
):
    registry = _get_registry(request)
    config = CheckConfig()

    # Save uploaded file to a temp directory
    tmp_dir = Path(tempfile.mkdtemp())
    file_path = tmp_dir / (file.filename or "upload")
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    file_size = file_path.stat().st_size
    if file_size > config.max_file_size_mb * 1024 * 1024:
        return JSONResponse(
            status_code=413,
            content={"detail": f"Bestand te groot (max {config.max_file_size_mb} MB)"},
        )

    ctx = FileContext(
        file_path=file_path,
        original_filename=file.filename or "upload",
        file_size_bytes=file_size,
    )

    report_id = str(uuid4())
    _reports[report_id] = None
    _contexts[report_id] = (ctx, config)

    return {"report_id": report_id}


@router.get("/validate/{report_id}/stream")
async def stream(report_id: str, request: Request):
    if report_id not in _contexts:
        return JSONResponse(status_code=404, content={"detail": "Report niet gevonden"})

    registry = _get_registry(request)
    ctx, config = _contexts[report_id]
    pipeline = PipelineRunner(registry)

    async def event_generator():
        # Pull events with a timeout so we can send SSE comment pings while a
        # slow check (e.g. large CSV parse) is running. Railway's load balancer
        # drops idle connections after ~60 s; a ping every 20 s keeps it alive.
        KEEPALIVE_INTERVAL = 20
        stream = pipeline.run_stream(ctx, config)
        try:
            while True:
                try:
                    event = await asyncio.wait_for(
                        stream.__anext__(), timeout=KEEPALIVE_INTERVAL
                    )
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
                    continue
                except StopAsyncIteration:
                    break

                yield f"data: {json.dumps(event, default=str)}\n\n"
                if event["type"] == "validation_complete":
                    _reports[report_id] = ValidationReport(**event["report"])
        finally:
            await stream.aclose()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/validate/{report_id}")
async def get_report(report_id: str):
    if report_id not in _reports:
        return JSONResponse(status_code=404, content={"detail": "Report niet gevonden"})
    report = _reports[report_id]
    if report is None:
        return JSONResponse(
            status_code=404,
            content={"detail": "Validatie nog niet afgerond"},
        )
    return report


@router.get("/checks")
async def list_checks(
    request: Request,
    format: str | None = Query(None, alias="format"),
):
    registry = _get_registry(request)
    checks = registry.all_checks()

    if format:
        fmt_upper = format.upper()
        checks = [c for c in checks if c.formats and any(f.value == fmt_upper for f in c.formats)]

    return [
        {
            "check_id": c.check_id,
            "name": c.name,
            "phase": c.phase,
            "description": c.description,
            "formats": [f.value for f in c.formats] if c.formats else None,
        }
        for c in checks
    ]
