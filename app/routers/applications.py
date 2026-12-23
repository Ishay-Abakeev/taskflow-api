from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models
from app.database import get_db
from app.routers.auth import get_current_user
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
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
):
    # Attach the authenticated user as the owner of the new row
    new_app = models.Application(
        **payload.model_dump(),
        owner_id=current_user.id,
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    return new_app


@router.get("/", response_model=list[ApplicationResponse])
def list_applications(
    status: ApplicationStatus | None = None,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
):
    stmt = select(models.Application).where(
        models.Application.owner_id == current_user.id
    )
    if status is not None:
        stmt = stmt.where(models.Application.status == status)
    return list(db.scalars(stmt).all())


@router.get("/count")
def count_applications(
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
):
    stmt = (
        select(func.count())
        .select_from(models.Application)
        .where(models.Application.owner_id == current_user.id)
    )
    total = db.scalar(stmt)
    return {"total": total}


@router.get("/{app_id}", response_model=ApplicationResponse)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
):
    # Scope lookup by both id and owner_id to prevent cross-user access
    stmt = select(models.Application).where(
        models.Application.id == app_id,
        models.Application.owner_id == current_user.id,
    )
    app = db.scalar(stmt)
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/{app_id}", response_model=ApplicationResponse)
def update_application(
    app_id: int,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
):
    stmt = select(models.Application).where(
        models.Application.id == app_id,
        models.Application.owner_id == current_user.id,
    )
    app = db.scalar(stmt)
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(app, field, value)

    db.commit()
    db.refresh(app)
    return app


@router.delete("/{app_id}", status_code=204)
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),  # noqa: B008
    current_user: models.User = Depends(get_current_user),  # noqa: B008
) -> Response:
    stmt = select(models.Application).where(
        models.Application.id == app_id,
        models.Application.owner_id == current_user.id,
    )
    app = db.scalar(stmt)
    if app is None:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(app)
    db.commit()
    return Response(status_code=204)