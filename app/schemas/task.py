from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from app.models.task import TaskStatus


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    status: TaskStatus = TaskStatus.todo
    is_important: bool = False
    due_at: Optional[datetime] = None


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[TaskStatus] = None
    is_important: Optional[bool] = None
    due_at: Optional[datetime] = None


class TaskRead(BaseModel):
    id: int
    title: str
    description: str
    status: TaskStatus
    is_important: bool
    created_at: datetime
    due_at: Optional[datetime]
    owner_id: int

    model_config = {"from_attributes": True}


class TaskShareCreate(BaseModel):
    user_email: EmailStr


class TaskShareRead(BaseModel):
    user_id: int
    email: EmailStr