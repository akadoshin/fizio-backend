from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import create_tables
from app.routers import auth, members, gyms, workouts, machines, queue


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_tables()
    yield
    # Shutdown (cleanup if needed)


app = FastAPI(
    title="Fizio API",
    description="SaaS B2B platform for gyms with AI-powered training",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(members.router)
app.include_router(gyms.router)
app.include_router(workouts.router)
app.include_router(machines.router)
app.include_router(queue.router)


@app.get("/health", tags=["system"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "env": settings.APP_ENV,
        "version": "0.1.0",
    }


@app.get("/", tags=["system"])
async def root():
    return {"message": f"Welcome to {settings.APP_NAME} API — /docs for Swagger UI"}
