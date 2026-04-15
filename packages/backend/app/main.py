from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.engine.registry import CheckRegistry

    registry = CheckRegistry()
    registry.discover()
    app.state.registry = registry
    yield


app = FastAPI(
    title="DataPraat Validation Engine",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.v1.health import router as health_router  # noqa: E402
from app.api.v1.upload import router as upload_router  # noqa: E402

app.include_router(health_router)
app.include_router(upload_router)
