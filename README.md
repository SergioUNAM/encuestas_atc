# ATC Encuestas

Monorepo para una webapp de encuestas ATC con `FastAPI`, `React + TypeScript` y `PostgreSQL`.

## Estructura

- `apps/api`: backend FastAPI, SQLAlchemy, Alembic y pruebas.
- `apps/web`: frontend Vite + React.
- `infra`: Docker Compose y configuración local.

## Desarrollo local

1. Copiar variables de entorno:
   - `Copy-Item apps/api/.env.example apps/api/.env`
   - `Copy-Item apps/web/.env.example apps/web/.env`
2. Levantar stack dev completo con hot reload:
   - `docker compose -f infra/docker-compose.yml up --build -d`
   - Postgres queda expuesto en `localhost:5433`
   - API queda en `http://localhost:8000`
   - Frontend queda en `http://localhost:5140`
3. Backend:
   - `python -m venv .venv`
   - `.\\.venv\\Scripts\\Activate.ps1`
   - `pip install -r apps/api/requirements-dev.txt`
   - `alembic -c apps/api/alembic.ini upgrade head`
   - `python apps/api/scripts/seed_default_users.py`
   - `uvicorn app.main:app --reload --app-dir apps/api`
4. Frontend:
   - `npm.cmd install`
   - `npm.cmd run dev --workspace web`

## Docker dev

- `api` usa `uvicorn --reload` con bind mount de `apps/api`
- `web` usa `vite` con bind mount del repo y polling activado para Docker Desktop/Windows
- Los cambios de código se reflejan sin reconstruir imágenes

## Seed inicial

Crear roles y usuarios base de forma explícita:

- `python apps/api/scripts/seed_default_users.py`

Se generan, si no existen:

- `admin@atc.example.com / Admin123!`
- `supervisor@atc.example.com / Supervisor123!`
- `agente@atc.example.com / Agente123!`

## Seed demo para analytics

- Carga una encuesta demo de calidad del servicio con links y respuestas simuladas:
  - `docker compose -f infra/docker-compose.yml exec -T api python /app/scripts/seed_demo_survey_data.py`
- El script regenera solo su propio dataset demo y deja un link reutilizable listo para probar.
