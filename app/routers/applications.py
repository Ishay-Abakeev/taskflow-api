

from datetime import datetime

from fastapi import APIRouter, HTTPException, Response

from app.schemas import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatus,
    ApplicationUpdate,
)

router = APIRouter(prefix="/applications", tags=["applications"])
applications_db :list[ApplicationResponse] = []  # In-memory database for demonstration purposes
next_id=1

@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_application(payload: ApplicationCreate) -> ApplicationResponse:
    global next_id
    now = datetime.now()
    new_app = ApplicationResponse(
        id=next_id,
        **payload.model_dump(),
        created_at=now,
        updated_at=now,
    )
    applications_db.append(new_app)
    next_id += 1
    return new_app

@router.get("/", response_model=list[ApplicationResponse])
def list_applications(status: ApplicationStatus | None = None) -> list[ApplicationResponse]:
    if status:
        return [app for app in applications_db if app.status == status]
    return applications_db

@router.get("/{app_id}", response_model=ApplicationResponse)
def get_application(app_id: int) -> ApplicationResponse:
    for app in applications_db:
        if app.id == app_id:
            return app
    raise HTTPException(status_code=404, detail="Application not found")

@router.patch("/{app_id}", response_model=ApplicationResponse)
def update_application(app_id: int, payload: ApplicationUpdate) -> ApplicationResponse:
    for index, app in enumerate(applications_db):
        if app.id == app_id:
            updates = payload.model_dump(exclude_unset=True)
            updates["updated_at"] = datetime.now()
            updated_app = app.model_copy(update=updates)
            applications_db[index] = updated_app
            return updated_app
    raise HTTPException(status_code=404, detail="Application not found")


@router.delete("/{app_id}", status_code=204)
def delete_application(app_id: int) -> Response:
    for index, app in enumerate(applications_db):
        if app.id == app_id:
            applications_db.pop(index)
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail="Application not found")