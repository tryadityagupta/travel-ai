"""FastAPI entry point for the Travel AI backend."""

import logging
import os

from fastapi import FastAPI

from api.routes import router


logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)

app = FastAPI(
    title="Travel AI",
    version="0.2.0",
    description="Guided, multi-user voice travel itinerary planning.",
)
app.include_router(router)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Small health endpoint for local checks and future deployment probes."""

    return {"status": "ok"}
