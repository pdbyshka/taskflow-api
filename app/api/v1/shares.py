from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.task_share import TaskShare
from app.models.user import User
from app.schemas.task import TaskShareCreate, TaskShareRead
from app.services import auth as auth_service
from app.services import tasks as task_service

router = APIRouter(prefix="/tasks", tags=["sharing"])


@router.post("/{task_id}/share", response_model=TaskShareRead, status_code=201)
def share_task(
    task_id: int,
    payload: TaskShareCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = task_service.get_accessible_task(db, task_id, user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Only owner can share task")

    target = auth_service.get_by_email(db, payload.user_email)
    if not target:
        raise HTTPException(status_code=404, detail="User not found")
    if target.id == user.id:
        raise HTTPException(status_code=400, detail="Cannot share with yourself")

    task_service.share_task(db, task, target.id)
    return TaskShareRead(user_id=target.id, email=target.email)


@router.get("/{task_id}/shares", response_model=list[TaskShareRead])
def list_shares(
    task_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = task_service.get_accessible_task(db, task_id, user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    shares = (
        db.query(TaskShare)
        .options(joinedload(TaskShare.user))
        .filter(TaskShare.task_id == task.id)
        .all()
    )
    return [TaskShareRead(user_id=s.user_id, email=s.user.email) for s in shares]


@router.delete("/{task_id}/share/{user_id}", status_code=204)
def unshare_task(
    task_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    task = task_service.get_accessible_task(db, task_id, user.id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.owner_id != user.id:
        raise HTTPException(status_code=403, detail="Only owner can unshare task")

    task_service.unshare_task(db, task, user_id)