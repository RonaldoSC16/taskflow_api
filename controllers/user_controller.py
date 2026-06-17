from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from config.database import get_db
from models.user_model import User
from schemas.user_schema import UserUpdate, UserResponse, ChangePasswordRequest, RoleUpdate
from services.user_service import UserService
from utils.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/users", tags=["Usuarios"])


# --- Perfil (RF-05) ---
@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    # El usuario ya viene resuelto por la dependency; solo lo devolvemos.
    return current_user


@router.put("/me", response_model=UserResponse)
def update_my_profile(
    data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    return service.update_profile(current_user, data)


# --- Cambio de contrasena (RF-06) ---
@router.post("/me/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_my_password(
    data: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = UserService(db)
    service.change_password(current_user, data)
    return None


# --- Admin: listar usuarios (RF-07) ---
@router.get("", response_model=list[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    service = UserService(db)
    return service.list_users()


# --- Admin: cambiar rol de un usuario (RF-07) ---
@router.put("/{user_id}/role", response_model=UserResponse)
def change_user_role(
    user_id: int,
    data: RoleUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    service = UserService(db)
    return service.change_role(user_id, data)
