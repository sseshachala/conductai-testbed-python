from fastapi import FastAPI
from app.database import engine
from app import models
from app.routers import posts, comments

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="ConductAI Testbed — Engineering Blog API",
    description="A sample engineering blog API used as a testbed for AI agents.",
    version="1.0.0",
)

app.include_router(posts.router)
app.include_router(comments.router)


@app.get("/")
def root():
    return {
        "service": "conductai-testbed-python",
        "description": "Engineering Blog API",
        "docs": "/docs",
    }


@app.get("/healthz")
def health():
    return {"status": "ok"}

# TODO: add input validation for post creation
