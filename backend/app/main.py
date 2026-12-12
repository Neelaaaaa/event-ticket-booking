
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app import models  # noqa: F401  (registers all tables)
from app.core.bootstrap import seed_admin_from_settings
from app.core.config import settings
from app.core.exceptions import AppError
from app.db.database import Base, engine
from app.routers import auth, bookings, events


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Create tables when the server starts (if they don't exist yet)
    Base.metadata.create_all(bind=engine)

    # Create or promote the admin account if ADMIN_EMAIL / ADMIN_PASSWORD are set
    seed_admin_from_settings()

    yield


app = FastAPI(title="Event Ticket Booking API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppError)
async def handle_app_error(_: Request, exc: AppError):
    """Turns our custom service errors into clean JSON responses."""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)


@app.get("/api/health")
def health_check():
    """Simple endpoint to confirm the API is running."""
    return {"status": "ok"}
