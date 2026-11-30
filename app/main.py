import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from prometheus_client import Counter, Histogram

from app.config import get_settings
from app.db import Base, engine
from app.routers import admin, auth, health, tasks

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("api")

REQUESTS = Counter("http_requests_total", "HTTP requests", ["method", "path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["method", "path"])


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Simple schema bootstrap; a larger project would run Alembic migrations.
    Base.metadata.create_all(engine)
    logger.info("started env=%s", get_settings().environment)
    yield


app = FastAPI(title="Cloud-Native Task API", version="1.0.0", lifespan=lifespan)


@app.middleware("http")
async def observe(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    route = request.scope.get("route")
    path = route.path if route else "unmatched"
    REQUESTS.labels(request.method, path, response.status_code).inc()
    LATENCY.labels(request.method, path).observe(time.perf_counter() - start)
    return response


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(admin.router)
