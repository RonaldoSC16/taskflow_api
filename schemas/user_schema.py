from datetime import datetime

from pydantic import BaseModel

from utils.enums import UserRole


# --- Register (Rama 2) ---
class UserCreate(BaseModel):
    email: str
    full_name: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    is_active: bool
    role: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Login (Rama 3) ---
class LoginRequest(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Perfil (RF-05) ---
class UserUpdate(BaseModel):
    # Ambos opcionales: el usuario edita lo que quiera.
    full_name: str | None = None
    email: str | None = None


# --- Cambio de contrasena (RF-06) ---
class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


# --- Roles / admin (RF-07) ---
class RoleUpdate(BaseModel):
    role: UserRole
