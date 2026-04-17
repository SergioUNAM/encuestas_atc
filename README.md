# Survey Builder

Monorepo para un survey builder con `FastAPI`, `React + TypeScript` y `PostgreSQL`.

La etapa actual del producto esta enfocada en:

- crear encuestas
- publicar links publicos reutilizables
- capturar respuestas
- revisar analitica de resultados

Las integraciones tipo CRM quedan fuera del alcance actual. El codigo puede conservar puntos de extension para futuro, pero el flujo activo no depende de clientes, agentes ni supervisores.

## Estructura

- `apps/api`: backend FastAPI, SQLAlchemy, Alembic y pruebas
- `apps/web`: frontend Vite + React
- `infra`: Docker Compose y configuracion local
- `ARCHITECTURE.md`: reglas de arquitectura y limites de capa

## Desarrollo local

1. Copiar variables de entorno:
   - `Copy-Item apps/api/.env.example apps/api/.env`
   - `Copy-Item apps/web/.env.example apps/web/.env`
2. Levantar stack dev completo con hot reload:
   - `docker compose -f infra/docker-compose.yml up --build -d`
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

Servicios por defecto:

- API: `http://localhost:8000`
- Frontend: `http://localhost:5140`
- Postgres: `localhost:5433`

## Usuario inicial

Crear el usuario base de administracion:

- `python apps/api/scripts/seed_default_users.py`

Si no existe, se genera:

- `admin@surveybuilder.example.com / Admin123!`

## Seed demo para analytics

Carga una encuesta demo con links publicos y respuestas simuladas:

- `docker compose -f infra/docker-compose.yml exec -T api python /app/scripts/seed_demo_survey_data.py`

Opciones utiles:

- `--links-per-creator`
- `--responses-per-link`
- `--seed`

El script regenera solo su dataset demo y deja un link publico listo para pruebas manuales.

## Validacion

- Backend: `pytest apps/api/tests`
- Frontend lint: `npm.cmd --prefix apps/web run lint`
- Frontend test: `npm.cmd --prefix apps/web run test`
- Frontend build: `npm.cmd --prefix apps/web run build`
