from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.task_share import TaskShare


def _accessible_tasks_query(user_id: int):
    """Задачи, к которым у пользователя есть доступ: свои + расшаренные с ним."""
    shared_task_ids = select(TaskShare.task_id).where(TaskShare.user_id == user_id)
    return select(Task).where(
        or_(Task.owner_id == user_id, Task.id.in_(shared_task_ids))
    )


def list_tasks(
    db: Session,
    user_id: int,
    status: Optional[TaskStatus] = None,
    important: Optional[bool] = None,
    limit: int = 20,
    offset: int = 0,
) -> list[Task]:
    query = _accessible_tasks_query(user_id)

    if status is not None:
        query = query.where(Task.status == status.value)
    if important is not None:
        query = query.where(Task.is_important == important)

    query = query.order_by(Task.id.desc()).offset(offset).limit(limit)
    return list(db.scalars(query).all())


def list_overdue(db: Session, user_id: int) -> list[Task]:
    now = datetime.now(timezone.utc)
    query = (
        _accessible_tasks_query(user_id)
        .where(Task.due_at < now, Task.status != TaskStatus.done.value)
        .order_by(Task.due_at)
    )
    return list(db.scalars(query).all())


def get_accessible_task(db: Session, task_id: int, user_id: int) -> Task | None:
    query = _accessible_tasks_query(user_id).where(Task.id == task_id)
    return db.scalar(query)


def create_task(db: Session, owner_id: int, data: dict) -> Task:
    task = Task(**data, owner_id=owner_id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task: Task, data: dict) -> Task:
    for field, value in data.items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()


def share_task(db: Session, task: Task, user_id: int) -> TaskShare:
    existing = (
        db.query(TaskShare)
        .filter(TaskShare.task_id == task.id, TaskShare.user_id == user_id)
        .first()
    )
    if existing:
        return existing

    share = TaskShare(task_id=task.id, user_id=user_id)
    db.add(share)
    db.commit()
    db.refresh(share)
    return share


def unshare_task(db: Session, task: Task, user_id: int) -> None:
    share = (
        db.query(TaskShare)
        .filter(TaskShare.task_id == task.id, TaskShare.user_id == user_id)
        .first()
    )
    if share:
        db.delete(share)
        db.commit()


def list_shares(db: Session, task: Task) -> list[TaskShare]:
    return list(db.query(TaskShare).filter(TaskShare.task_id == task.id).all())