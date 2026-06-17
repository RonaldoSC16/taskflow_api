from contextlib import asynccontextmanager

from fastapi import FastAPI

from config.database import Base, engine

# Importamos los modelos para que SQLAlchemy los registre y cree sus tablas.
from models.user_model import User  # noqa: F401
from models.task_model import Task  # noqa: F401

# Routers de cada modulo.
from controllers.auth_controller import router as auth_router
from controllers.user_controller import router as user_router
from controllers.task_controller import router as task_router

from middleware.error_handler import register_exception_handlers


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al arrancar: crea las tablas en MySQL si no existen.
    Base.metadata.create_all(bind=engine)
    yield
    # (Aqui iria codigo de apagado, si lo necesitaramos.)


app = FastAPI(
    title="TaskFlow API",
    description="API de gestion de tareas - Arquitectura en Capas (FastAPI + MySQL)",
    version="1.0.0",
    lifespan=lifespan,
)

# Manejo de errores centralizado (RNF-02): respuestas JSON consistentes.
register_exception_handlers(app)

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(task_router)


@app.get("/", tags=["Root"])
async def bienvenida():
    return {"mensaje": "Bienvenido a la API de TaskFlow", "docs": "/docs"}
