from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user
from app.storage import get_storage

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user

@router.get("/{user_id}")
def get_user(user_id: int, current_user: dict = Depends(get_current_user), storage=Depends(get_storage)):
    tasks = storage.get_user_tasks(user_id)
    return {"user_id": user_id, "task_count": len(tasks)}