from enum import Enum


class TaskStatus(str, Enum):
    """Estados posibles de una tarea (RF-04)."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"


class TaskPriority(str, Enum):
    """Prioridades posibles de una tarea (RF-03)."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class UserRole(str, Enum):
    """Roles posibles de un usuario (RF-07)."""
    USER = "user"
    ADMIN = "admin"
