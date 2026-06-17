from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.user_model import User
from repositories.user_repository import UserRepository
from schemas.user_schema import UserUpdate, ChangePasswordRequest, RoleUpdate
from utils.security import hash_password, verify_password


class UserService:
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)

    # --- Perfil (RF-05) ---
    def update_profile(self, current_user: User, data: UserUpdate) -> User:
        # Si quiere cambiar el correo, validamos que el nuevo no exista ya.
        if data.email is not None and data.email != current_user.email:
            existing = self.user_repository.get_by_email(data.email)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Ya existe un usuario con ese correo electronico",
                )
            current_user.email = data.email

        if data.full_name is not None:
            current_user.full_name = data.full_name

        return self.user_repository.update(current_user)

    # --- Cambio de contrasena (RF-06) ---
    def change_password(self, current_user: User, data: ChangePasswordRequest) -> None:
        # Por seguridad, exigimos la contrasena actual antes de cambiarla.
        if not verify_password(data.current_password, current_user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La contrasena actual no es correcta",
            )

        current_user.hashed_password = hash_password(data.new_password)
        self.user_repository.update(current_user)

    # --- Admin: listar usuarios (RF-07) ---
    def list_users(self) -> list[User]:
        return self.user_repository.get_all()

    # --- Admin: cambiar rol (RF-07) ---
    def change_role(self, user_id: int, data: RoleUpdate) -> User:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Usuario no encontrado",
            )
        user.role = data.role.value
        return self.user_repository.update(user)
