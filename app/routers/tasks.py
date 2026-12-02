from fastapi import APIRouter

from app.schemas import TaskCreate, TaskResponse

router = APIRouter(prefix="/tasks", tags=["tasks"])

tasks_db: list[TaskResponse] = []
next_id = 1


@router.get("/", response_model=list[TaskResponse])
def list_tasks():
    return tasks_db


@router.post("/", response_model=TaskResponse, status_code=201)
def create_task(task: TaskCreate):
    global next_id
    new_task = TaskResponse(
        id=next_id,
        title=task.title,
        description=task.description,
    )
    next_id += 1
    tasks_db.append(new_task)
    return new_task