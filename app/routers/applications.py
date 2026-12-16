from datetime import date

from fastapi import APIRouter, HTTPException, Response

from app.schemas import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatus,
    ApplicationUpdate,
)

router = APIRouter(prefix="/applications", tags=["applications"])
applications_db: list[ApplicationResponse] = []
next_id = 1


@router.post("/", response_model=ApplicationResponse, status_code=201)
def create_application(payload: ApplicationCreate) -> ApplicationResponse:
    global next_id
    today = date.today()
    new_app = ApplicationResponse(
        id=next_id,
        **payload.model_dump(),
        created_at=today,
        updated_at=today,
    )
    applications_db.append(new_app)
    next_id += 1
    return new_app


@router.get("/", response_model=list[ApplicationResponse])
def list_applications(status: ApplicationStatus | None = None) -> list[ApplicationResponse]:
    if status is None:
        return applications_db

    filtered: list[ApplicationResponse] = []
    for app in applications_db:
        if app.status == status:
            filtered.append(app)
    return filtered

@router.get("/count")
def count_applications():
    return {"total": len(applications_db)}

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
            updates["updated_at"] = date.today()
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