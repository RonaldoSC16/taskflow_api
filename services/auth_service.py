from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.user_model import User
from repositories.user_repository import UserRepository
from schemas.user_schema import UserCreate, LoginRequest, Token
from utils.security import hash_password, verify_password, create_access_token


class AuthService:
    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)

    # --- Register (Rama 2) ---
    def register(self, user_data: UserCreate) -> User:
        existing_user = self.user_repository.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un usuario con ese correo electronico",
            )

        new_user = User(
            email=user_data.email,
            full_name=user_data.full_name,
            hashed_password=hash_password(user_data.password),
        )

        return self.user_repository.create(new_user)

    # --- Login (Rama 3) ---
    def login(self, login_data: LoginRequest) -> Token:
        user = self.user_repository.get_by_email(login_data.email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales invalidas",
            )

        if not verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciales invalidas",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuario desactivado",
            )

        access_token = create_access_token(data={"sub": str(user.id)})
        return Token(access_token=access_token)
