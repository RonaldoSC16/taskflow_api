from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.task_model import Task
from repositories.task_repository import TaskRepository
from schemas.task_schema import TaskCreate, TaskUpdate
from utils.enums import TaskStatus


# Transiciones de estado permitidas (RF-04).
# Regla del cliente: una tarea NO puede pasar de "pending" directo a "done";
# debe pasar primero por "in_progress". Permitimos reabrir (done -> in_progress)
# para mantener trazabilidad, pero no el salto prohibido.
ALLOWED_TRANSITIONS = {
    TaskStatus.PENDING: {TaskStatus.PENDING, TaskStatus.IN_PROGRESS},
    TaskStatus.IN_PROGRESS: {TaskStatus.IN_PROGRESS, TaskStatus.PENDING, TaskStatus.DONE},
    TaskStatus.DONE: {TaskStatus.DONE, TaskStatus.IN_PROGRESS},
}


class TaskService:
    def __init__(self, db: Session):
        self.task_repository = TaskRepository(db)

    def list_tasks(self, owner_id: int) -> list[Task]:
        return self.task_repository.get_all_by_owner(owner_id)

    def list_all_tasks(self) -> list[Task]:
        # Admin: ver todas las tareas de todos los usuarios (RF-07).
        return self.task_repository.get_all()

    def get_task(self, task_id: int, owner_id: int) -> Task:
        return self._get_owned_task_or_404(task_id, owner_id)

    def create_task(self, task_data: TaskCreate, owner_id: int) -> Task:
        new_task = Task(
            title=task_data.title,
            description=task_data.description,
            priority=task_data.priority.value,
            status=TaskStatus.PENDING.value,  # estado inicial obligatorio (RF-03)
            owner_id=owner_id,
        )
        return self.task_repository.create(new_task)

    def update_task(self, task_id: int, task_data: TaskUpdate, owner_id: int) -> Task:
        task = self._get_owned_task_or_404(task_id, owner_id)

        # Validar la transicion de estado SOLO si el usuario quiere cambiar el estado.
        if task_data.status is not None:
            current = TaskStatus(task.status)
            new_status = task_data.status
            if new_status not in ALLOWED_TRANSITIONS[current]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Transicion de estado invalida: '{current.value}' -> "
                        f"'{new_status.value}'. Una tarea debe pasar por 'in_progress' "
                        f"antes de completarse."
                    ),
                )
            task.status = new_status.value

        # Actualizar el resto de campos solo si vienen en el request.
        if task_data.title is not None:
            task.title = task_data.title
        if task_data.description is not None:
            task.description = task_data.description
        if task_data.priority is not None:
            task.priority = task_data.priority.value

        return self.task_repository.update(task)

    def delete_task(self, task_id: int, owner_id: int) -> None:
        task = self._get_owned_task_or_404(task_id, owner_id)
        self.task_repository.delete(task)

    # --- Helper privado ---
    def _get_owned_task_or_404(self, task_id: int, owner_id: int) -> Task:
        task = self.task_repository.get_by_id(task_id)
        # Si no existe, O si existe pero es de otro usuario, respondemos 404.
        # Devolver 404 (en vez de 403) evita filtrar que la tarea existe (RF-03).
        if task is None or task.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="La tarea no fue encontrada",
            )
        return task
