from fastapi import FastAPI

from app import models  # noqa: F401
from app.database import Base, engine
from app.routers import applications, auth

Base.metadata.create_all(bind=engine)

app = FastAPI(title="JobTracker API")
app.include_router(applications.router)
app.include_router(auth.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}