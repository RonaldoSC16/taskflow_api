"""
Prueba automatica de la API TaskFlow.

Como usarlo:
  1. En una terminal, arranca el servidor:  uvicorn main:app --reload
  2. En OTRA terminal:                       pip install requests
                                             python test_api.py

Prueba el flujo completo contra el servidor que este corriendo en
http://localhost:8000 (la base que use el servidor, en tu caso MySQL).
"""
import time
import requests

BASE = "http://localhost:8000"

ok = 0
fail = 0


def check(name, condition):
    global ok, fail
    if condition:
        ok += 1
        print(f"  OK    {name}")
    else:
        fail += 1
        print(f"  FALLO {name}")


def main():
    # Email unico por corrida para no chocar con registros previos.
    email = f"juan_{int(time.time())}@mail.com"

    print("== AUTENTICACION ==")
    r = requests.post(f"{BASE}/auth/register", json={
        "email": email, "full_name": "Juan Perez", "password": "clave123"
    })
    check("register devuelve 201", r.status_code == 201)
    check("register no expone la password",
          "password" not in r.json() and "hashed_password" not in r.json())

    r = requests.post(f"{BASE}/auth/register", json={
        "email": email, "full_name": "Otro", "password": "x"
    })
    check("register con email duplicado da 409", r.status_code == 409)

    r = requests.post(f"{BASE}/auth/login", json={"email": email, "password": "mala"})
    check("login con password incorrecta da 401", r.status_code == 401)

    r = requests.post(f"{BASE}/auth/login", json={"email": email, "password": "clave123"})
    check("login correcto da 200", r.status_code == 200)
    token = r.json().get("access_token")
    check("login devuelve access_token", bool(token))
    headers = {"Authorization": f"Bearer {token}"}

    print("== PROTECCION ==")
    r = requests.get(f"{BASE}/tasks")
    check("GET /tasks sin token da 401", r.status_code == 401)

    print("== CRUD DE TAREAS ==")
    r = requests.post(f"{BASE}/tasks", headers=headers, json={
        "title": "Preparar informe Q2",
        "description": "Revisar metricas de envio",
        "priority": "high",
    })
    check("crear tarea da 201", r.status_code == 201)
    task = r.json()
    check("tarea nace en estado pending", task.get("status") == "pending")
    tid = task.get("id")

    r = requests.get(f"{BASE}/tasks", headers=headers)
    check("listar tareas funciona", r.status_code == 200 and len(r.json()) >= 1)

    r = requests.get(f"{BASE}/tasks/{tid}", headers=headers)
    check("ver detalle de la tarea funciona", r.status_code == 200)

    print("== MAQUINA DE ESTADOS ==")
    r = requests.put(f"{BASE}/tasks/{tid}", headers=headers, json={"status": "done"})
    check("pending -> done esta PROHIBIDO (400)", r.status_code == 400)

    r = requests.put(f"{BASE}/tasks/{tid}", headers=headers, json={"status": "in_progress"})
    check("pending -> in_progress permitido", r.status_code == 200)

    r = requests.put(f"{BASE}/tasks/{tid}", headers=headers, json={"status": "done"})
    check("in_progress -> done permitido", r.status_code == 200)

    print("== PERFIL (RF-05) ==")
    r = requests.get(f"{BASE}/users/me", headers=headers)
    check("GET /users/me devuelve mi perfil", r.status_code == 200 and r.json().get("email") == email)
    r = requests.put(f"{BASE}/users/me", headers=headers, json={"full_name": "Juan P."})
    check("PUT /users/me edita el perfil", r.status_code == 200 and r.json().get("full_name") == "Juan P.")

    print("== CAMBIO DE CONTRASENA (RF-06) ==")
    r = requests.post(f"{BASE}/users/me/change-password", headers=headers,
                      json={"current_password": "mala", "new_password": "nueva123"})
    check("contrasena actual incorrecta da 400", r.status_code == 400)
    r = requests.post(f"{BASE}/users/me/change-password", headers=headers,
                      json={"current_password": "clave123", "new_password": "nueva123"})
    check("cambio de contrasena correcto da 204", r.status_code == 204)
    r = requests.post(f"{BASE}/auth/login", json={"email": email, "password": "nueva123"})
    check("login con la contrasena nueva funciona", r.status_code == 200)

    print("== ROLES / ADMIN (RF-07) ==")
    r = requests.get(f"{BASE}/users", headers=headers)
    check("usuario normal NO puede listar usuarios (403)", r.status_code == 403)
    r = requests.get(f"{BASE}/tasks/all", headers=headers)
    check("usuario normal NO puede ver todas las tareas (403)", r.status_code == 403)

    print("== AISLAMIENTO ENTRE USUARIOS ==")
    email2 = f"ana_{int(time.time())}@mail.com"
    requests.post(f"{BASE}/auth/register", json={
        "email": email2, "full_name": "Ana", "password": "ana123"
    })
    token2 = requests.post(f"{BASE}/auth/login", json={
        "email": email2, "password": "ana123"
    }).json()["access_token"]
    headers2 = {"Authorization": f"Bearer {token2}"}

    r = requests.get(f"{BASE}/tasks/{tid}", headers=headers2)
    check("otro usuario NO ve tu tarea (404)", r.status_code == 404)

    print("== ELIMINAR ==")
    r = requests.delete(f"{BASE}/tasks/{tid}", headers=headers)
    check("borrar tu tarea da 204", r.status_code == 204)

    print(f"\nRESULTADO: {ok} OK, {fail} FALLO")
    if fail == 0:
        print("Todo funciona correctamente.")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("No me pude conectar a http://localhost:8000")
        print("Asegurate de tener el servidor corriendo: uvicorn main:app --reload")
