from datetime import datetime

from pydantic import BaseModel

from utils.enums import TaskStatus, TaskPriority


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    # El estado inicial siempre es "pending" (RF-03), no lo recibe del usuario.


class TaskUpdate(BaseModel):
    # Todos opcionales: el usuario actualiza solo lo que quiera (PATCH-like).
    title: str | None = None
    description: str | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None


class TaskResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
