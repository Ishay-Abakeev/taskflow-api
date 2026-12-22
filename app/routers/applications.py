from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.schemas import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatus,
    ApplicationUpdate,
)

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
):
    # Create a new ORM row from validated Pydantic data
    new_app = models.Application(**payload.model_dump())
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app


@router.get("/", response_model=list[ApplicationResponse])
def list_applications(
    status: ApplicationStatus | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(models.Application)
    if status is not None:
        stmt = stmt.where(models.Application.status == status)
    return list(db.scalars(stmt).all())


@router.get("/count")
def count_applications(db: Session = Depends(get_db)):
    # Count rows directly in SQL instead of loading all objects into memory
    total = db.scalar(select(func.count()).select_from(models.Application))
    return {"total": total}


@router.get("/{app_id}", response_model=ApplicationResponse)
def get_application(app_id: int, db: Session = Depends(get_db)):
    app = db.get(models.Application, app_id)
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/{app_id}", response_model=ApplicationResponse)
def update_application(
    app_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
):
    app = db.get(models.Application, app_id)
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")

    # Apply only fields explicitly provided by the client
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(app, field, value)

    db.commit()
    db.refresh(app)
    return app


@router.delete("/{app_id}", status_code=204)
def delete_application(app_id: int, db: Session = Depends(get_db)) -> Response:
    app = db.get(models.Application, app_id)
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(app)
    db.commit()
    return Response(status_code=204)