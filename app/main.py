from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.database import connect_db, close_db
from app.routes.engine import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_db()
    yield
    await close_db()


app = FastAPI(
    title="AI-Driven Adaptive Diagnostic Engine",
    description="1D adaptive testing prototype using IRT + Anthropic AI.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)


@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "Adaptive Diagnostic Engine is running 🎯"}
