# JWT Backend API (FastAPI)

Este repositorio incluye una carpeta `backend` con una API en FastAPI que implementa autenticación JWT.

## Requisitos funcionales implementados

- Endpoint `POST /token` para autenticación con:
  - `username`: `admin`
  - `password`: `admin123`
- Respuesta con token JWT con expiración de **300 segundos**.
- Endpoint `POST /refresh` para refrescar el token.
- Gestión de dependencias con **Poetry**.
- Archivos para despliegue con Docker (`backend/Dockerfile` y `docker-compose.yml`).

## Estructura

- `/backend`: aplicación FastAPI gestionada con Poetry
- `/docker-compose.yml`: despliegue del servicio

## Ejecutar localmente con Poetry

```bash
cd backend
poetry install
poetry run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

La API quedará disponible en: `http://localhost:8000`

## Endpoints

### 1) Generar token

`POST /token`

Body JSON:

```json
{
  "username": "admin",
  "password": "admin123"
}
```

Ejemplo:

```bash
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### 2) Refrescar token

`POST /refresh`

Body JSON:

```json
{
  "token": "<jwt_actual>"
}
```

Ejemplo:

```bash
curl -X POST http://localhost:8000/refresh \
  -H "Content-Type: application/json" \
  -d '{"token":"<jwt_actual>"}'
```

## Ejecutar con Docker

Desde la raíz del proyecto:

```bash
docker compose up --build
```

La API quedará disponible en `http://localhost:8000`.

Variables de entorno opcionales:
- `APP_ENV` (`development` por defecto; en `production` exige credenciales/secret seguras)
- `JWT_SECRET` (se recomienda usar un valor largo y seguro)
- `AUTH_USERNAME` (por defecto: `admin`)
- `AUTH_PASSWORD` (por defecto: `admin123`)
