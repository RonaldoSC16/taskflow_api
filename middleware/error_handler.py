import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("taskflow")


def register_exception_handlers(app: FastAPI) -> None:
    """Registra el manejo de errores centralizado (RNF-02).

    Toda la app responde los errores con la MISMA forma JSON: {"error": "..."}.
    Asi el cliente nunca recibe un traceback ni un formato distinto segun la ruta.
    Esto vive en una sola pieza en vez de repetirse en cada controller.
    """

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        # Captura todos los HTTPException que lanzamos en los services
        # (404, 401, 403, 409, 400...) y los unifica en {"error": ...}.
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": exc.detail},
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # Errores de validacion de Pydantic (campos faltantes, tipos invalidos).
        # Los simplificamos a algo legible en vez del formato crudo de FastAPI.
        detalles = [
            {
                "campo": ".".join(str(p) for p in error["loc"] if p != "body"),
                "mensaje": error["msg"],
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"error": "Datos de entrada invalidos", "detalles": detalles},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        # Red de seguridad: cualquier error NO previsto se registra en el log
        # interno, pero al cliente solo le llega un mensaje generico (sin traceback).
        logger.exception("Error no controlado en %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Ocurrio un error interno en el servidor"},
        )
