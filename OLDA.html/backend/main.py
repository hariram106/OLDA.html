"""OLDA backend: serves the frontend, security headers, and the /api/auth routes."""
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from database.db import Base, engine
import models.models  # noqa: F401  (registers tables)
from routes.auth import router as auth_router
from routes.support import router as support_router
from services import mailer

@asynccontextmanager
async def lifespan(_):
    threading.Thread(target=mailer.deliver, daemon=True).start()  # send any owner emails still waiting
    yield

app = FastAPI(title="OLDA", docs_url=None, redoc_url=None, lifespan=lifespan)
Base.metadata.create_all(engine)

@app.middleware("http")
async def guards(request: Request, call_next):
    # CSRF guard: browsers send Origin on cross-site writes; it must match this site.
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        origin = request.headers.get("origin")
        if origin and urlparse(origin).netloc != request.headers.get("host"):
            return JSONResponse({"detail": "Request blocked."}, status_code=403)
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp

@app.get("/api/health")
async def health():
    return {"status": "ok"}

app.include_router(auth_router)
app.include_router(support_router)
app.mount("/", StaticFiles(directory=Path(__file__).resolve().parent.parent / "frontend", html=True), name="frontend")
