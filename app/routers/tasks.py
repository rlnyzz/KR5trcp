from fastapi import APIRouter, Depends, HTTPException, Query
from app.schemas import TaskCreate, TaskStatusUpdate
from app.dependencies import get_current_user
from app.storage import get_storage

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", status_code=201)
def create_task(task_data: TaskCreate, current_user: dict = Depends(get_current_user), storage=Depends(get_storage)):
    task = storage.create(task_data.model_dump(), current_user["id"])
    return task

@router.get("/")
def get_tasks(
    status: str | None = Query(None),
    min_priority: int | None = Query(None, ge=1, le=5),
    current_user: dict = Depends(get_current_user),
    storage=Depends(get_storage)
):
    tasks = storage.get_user_tasks(current_user["id"], status, min_priority)
    return tasks

@router.get("/{task_id}")
def get_task(task_id: int, current_user: dict = Depends(get_current_user), storage=Depends(get_storage)):
    task = storage.get_task(task_id)
    if not task or task.owner_id != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.patch("/{task_id}/status")
def update_task_status(task_id: int, update: TaskStatusUpdate, current_user: dict = Depends(get_current_user), storage=Depends(get_storage)):
    task = storage.get_task(task_id)
    if not task or task.owner_id != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    updated = storage.update_status(task_id, update.status.value)
    return updated

@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, current_user: dict = Depends(get_current_user), storage=Depends(get_storage)):
    task = storage.get_task(task_id)
    if not task or task.owner_id != current_user["id"]:
        raise HTTPException(status_code=404, detail="Task not found")
    storage.delete_task(task_id)