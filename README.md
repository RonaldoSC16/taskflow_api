# TaskFlow API — FastAPI + MySQL (Arquitectura en Capas)

API de gestion de tareas internas. Implementa **Register**, **Login con JWT**, el
**CRUD de Tareas** (con propiedad por usuario y maquina de estados), **perfil**,
**cambio de contrasena** y **roles/administracion**, siguiendo arquitectura en capas.

```
Controller -> Service -> Repository -> Modelo (MySQL)
```

## Como correrlo

1. Crear la base de datos en MySQL:
   ```sql
   CREATE DATABASE mybackendproject;
   ```
2. Crear el `.env` a partir del template y ajustar tus credenciales:
   ```bash
   cp .env.example .env
   ```
3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Arrancar:
   ```bash
   uvicorn main:app --reload
   ```
5. Abrir la documentacion: http://localhost:8000/docs

## Endpoints

| Metodo | Ruta                       | Descripcion                        | Acceso |
|--------|----------------------------|------------------------------------|--------|
| POST   | /auth/register             | Registro de usuario                | Publico |
| POST   | /auth/login                | Login (devuelve token JWT)         | Publico |
| GET    | /users/me                  | Ver mi perfil                      | Token   |
| PUT    | /users/me                  | Editar mi perfil (nombre, correo)  | Token   |
| POST   | /users/me/change-password  | Cambiar mi contrasena              | Token   |
| GET    | /users                     | Listar todos los usuarios          | Admin   |
| PUT    | /users/{id}/role           | Cambiar el rol de un usuario       | Admin   |
| GET    | /tasks                     | Listar mis tareas                  | Token   |
| POST   | /tasks                     | Crear tarea                        | Token   |
| GET    | /tasks/{id}                | Ver detalle de mi tarea            | Token   |
| PUT    | /tasks/{id}                | Actualizar mi tarea                | Token   |
| DELETE | /tasks/{id}                | Eliminar mi tarea                  | Token   |
| GET    | /tasks/all                 | Ver todas las tareas (supervision) | Admin   |

Para las rutas protegidas: hacer login, copiar el `access_token` y usar el boton
**Authorize** en `/docs` (o el header `Authorization: Bearer <token>`).

## Como crear el primer admin

Al registrarse, todos los usuarios quedan con rol `user`. El primer admin se crea
manualmente en la base (porque no hay ningun admin todavia que pueda promover):

```sql
UPDATE users SET role = 'admin' WHERE email = 'tu_correo@mail.com';
```

A partir de ahi, ese admin ya puede promover a otros usuarios con
`PUT /users/{id}/role`.

## Reglas de negocio implementadas

- **Propiedad (RF-03):** cada usuario solo ve y gestiona sus propias tareas. Si
  intenta acceder a una tarea ajena, recibe `404` (no se revela que existe).
- **Estado inicial (RF-03):** toda tarea nace en `pending`.
- **Maquina de estados (RF-04):** una tarea no puede saltar de `pending` a `done`;
  debe pasar por `in_progress`. Transiciones permitidas:
  - `pending -> in_progress`
  - `in_progress -> done` / `in_progress -> pending`
  - `done -> in_progress` (reabrir)
  - Cualquier otra (ej. `pending -> done`) devuelve `400`.
- **Perfil (RF-05):** al editar el correo se valida que el nuevo no exista (`409`).
- **Cambio de contrasena (RF-06):** se exige la contrasena actual; si no coincide,
  se rechaza con `400`.
- **Roles (RF-07):** las rutas de admin usan la dependency `require_admin`; un
  usuario normal recibe `403`.
- **Manejo de errores centralizado (RNF-02):** `middleware/error_handler.py` unifica
  todas las respuestas de error en la forma `{"error": "..."}`. Captura los
  `HTTPException`, los errores de validacion (422) y cualquier error inesperado
  (500), de modo que el cliente nunca recibe un traceback.
- **Seguridad:** passwords hasheadas con bcrypt; rutas protegidas con JWT;
  mismo mensaje "Credenciales invalidas" para email/password incorrectos.

## Que se corrigio de la base original

- `config/settings.py`: la variable se llamaba `DATABASES` y
  `ACCESS_TOKEN_EXPIRE_MINUTES` leia `"ALGORITHM"` por error (crasheaba al hacer `int(" ")`).
- `config/database.py`: `SessionLocal` y `db.close` se usaban sin parentesis (no
  abrian/cerraban sesion); `getdb` -> `get_db`.
- `main.py`: el `lifespan` no tenia `yield` ni estaba conectado a la app, asi que
  las tablas nunca se creaban.
- Carpeta `controller/` (singular) -> `controllers/` (plural, como los docs); se agrego `utils/`.

## Probarlo rapido

Con el servidor corriendo, en otra terminal:

```bash
pip install requests
python test_api.py
```

Corre el flujo de registro, login y CRUD e imprime OK/FALLO en cada paso. Las
rutas de admin se prueban mejor desde `/docs` despues de crear un admin con el
`UPDATE` de arriba.

## Estado del proyecto

- [x] Setup base y conexion a MySQL
- [x] Registro de usuarios (RF-01)
- [x] Login con JWT (RF-02)
- [x] CRUD de tareas con control de propiedad (RF-03)
- [x] Maquina de estados de tareas (RF-04)
- [x] Perfil de usuario: ver y editar (RF-05)
- [x] Cambio de contrasena (RF-06)
- [x] Roles y administracion (RF-07)
- [x] Manejo de errores centralizado (RNF-02)
- [x] Documentacion automatica con Swagger (RNF-04)
