# ATC Encuestas — Guía de Arquitectura y Convenciones

> **Versión:** 1.0 — Abril 2026  
> **Estado:** Vigente  
> Este documento es la fuente de verdad arquitectónica del proyecto. Toda decisión de diseño debe ser consistente con lo aquí definido, o este documento debe actualizarse antes de desviarse.

---

## Tabla de Contenidos

1. [Visión general del monorepo](#1-visión-general-del-monorepo)
2. [Backend — Capas de arquitectura (FastAPI)](#2-backend--capas-de-arquitectura-fastapi)
3. [Frontend — Capas de arquitectura (React + Vite)](#3-frontend--capas-de-arquitectura-react--vite)
4. [Reglas transversales](#4-reglas-transversales)
5. [Convenciones de código](#5-convenciones-de-código)
6. [Gestión de base de datos](#6-gestión-de-base-de-datos)
7. [Testing](#7-testing)
8. [Flujo de trabajo Git](#8-flujo-de-trabajo-git)

---

## 1. Visión general del monorepo

```
encuestas_telmovil/
├── apps/
│   ├── api/          # Backend: FastAPI + SQLAlchemy + Alembic
│   └── web/          # Frontend: React + TypeScript + Vite
├── infra/            # Docker Compose, configuración de infraestructura
├── ARCHITECTURE.md   # ← este archivo
├── style_guide.md    # Guía de redacción de copy para la UI
└── README.md         # Instrucciones de desarrollo local
```

El proyecto es un **monorepo**. Cada `app/` es un artefacto desplegable independiente que se comunica por HTTP (REST). No hay código compartido entre `api/` y `web/` fuera del contrato de la API (tipos y endpoints).

---

## 2. Backend — Capas de arquitectura (FastAPI)

El backend sigue una variante pragmática de **Clean Architecture** adaptada a FastAPI, con cuatro capas bien definidas. La dependencia siempre apunta hacia adentro: las capas externas conocen a las internas, pero nunca al revés.

```
┌─────────────────────────────────────────────┐
│           API Layer  (app/api/)             │  ← entrada HTTP, validación de request
├─────────────────────────────────────────────┤
│        Service Layer  (app/services/)       │  ← lógica de negocio
├─────────────────────────────────────────────┤
│         Model Layer   (app/models/)         │  ← entidades de dominio (ORM)
├─────────────────────────────────────────────┤
│     Infrastructure    (app/db/, app/core/)  │  ← sesión DB, config, seguridad
└─────────────────────────────────────────────┘
```

### 2.1 API Layer — `app/api/`

**Responsabilidad:** Recibir peticiones HTTP, validar input con Pydantic, delegar a la capa de servicios y devolver la respuesta.

**Estructura:**
```
app/api/
├── deps.py           # Dependencias de FastAPI (get_db, get_current_user, etc.)
└── routes/
    ├── __init__.py
    ├── auth.py
    ├── surveys.py
    ├── survey_templates.py
    ├── survey_links.py
    ├── responses.py
    ├── customers.py
    ├── dashboard.py
    └── public_surveys.py
```

**Reglas:**
- Un router = un dominio de negocio.
- Los routes **nunca** importan `Session` directamente para hacer queries; eso es responsabilidad del `Service Layer`.
- Los routes **nunca** contienen lógica de negocio condicional (`if user.role == ...`). Esa lógica va en el servicio.
- Los parámetros de entrada se validan con Pydantic (schemas en `app/schemas/`).
- El tipo de retorno de cada endpoint debe declararse explícitamente con `response_model=`.

**Ejemplo canónico:**
```python
# ✅ CORRECTO
@router.get("", response_model=DashboardPayload)
def dashboard(
    filters: DashboardFilters = Depends(),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardPayload:
    return get_dashboard_metrics(db, current_user, filters)

# ❌ INCORRECTO — lógica de negocio en el route
@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if current_user.role.code == "agent":
        ...  # NO, esto va en el servicio
```

---

### 2.2 Service Layer — `app/services/`

**Responsabilidad:** Contener toda la lógica de negocio. Orquesta queries, aplica reglas de acceso por rol, transforma datos y devuelve objetos de dominio o schemas Pydantic.

**Estructura:**
```
app/services/
├── auth.py
├── dashboard.py
└── survey.py
```

**Reglas:**
- Una función de servicio recibe `db: Session` como primer argumento y modelos/primitivos como argumentos restantes.
- Los servicios **pueden** importar modelos ORM y schemas.
- Los servicios **no** importan `APIRouter`, `Request`, ni nada de FastAPI. Eso los mantiene testeables de forma independiente al framework.
- Las funciones privadas (helpers internos del módulo) se nombran con prefijo `_`.
- Si un servicio crece demasiado, se divide en módulos más específicos (e.g., `services/dashboard/` como sub-package).
- Las reglas de autorización por rol **siempre** se implementan en el servicio, nunca en el route ni en el modelo.

**Ejemplo canónico:**
```python
# app/services/dashboard.py

def get_dashboard_metrics(
    db: Session,
    current_user: User,
    start_date: datetime | None = None,
    ...
) -> DashboardPayload:
    filters = _build_link_filters(start_date, end_date)
    _apply_role_scope(filters, current_user)   # autorización aquí
    ...

def _build_link_filters(...):   # helper privado
    ...
```

---

### 2.3 Schema Layer — `app/schemas/`

**Responsabilidad:** Definir los contratos de entrada/salida de la API usando Pydantic. Separa la representación HTTP de los modelos ORM.

**Estructura:**
```
app/schemas/
├── auth.py
├── customer.py
├── dashboard.py
└── survey.py
```

**Reglas:**
- Un archivo de schema por dominio, espejando el de `routes/` y `services/`.
- Los schemas **no** importan modelos ORM.
- Usar `model_config = ConfigDict(from_attributes=True)` en schemas que se construyan desde instancias ORM.
- Nombrar con sufijos descriptivos: `*Create`, `*Update`, `*Response`, `*Payload`.
- Campos opcionales con `None` como default explícito: `field: str | None = None`.

---

### 2.4 Model Layer — `app/models/`

**Responsabilidad:** Definir las entidades de dominio como tablas ORM (SQLAlchemy 2.x con `Mapped`).

**Estructura:**
```
app/models/
├── __init__.py       # importa todos los modelos para que Alembic los detecte
├── user.py
├── survey.py
└── customer.py
```

**Reglas:**
- Un archivo por entidad principal o agrupación lógica estrecha (e.g., `survey.py` contiene `Survey`, `SurveyTemplate`, `SurveyQuestion`, etc.).
- Los modelos ORM **no** contienen lógica de negocio. Solo definen columnas, relaciones y restricciones de BD.
- Los enums de dominio van en el mismo archivo que el modelo que los usa (e.g., `QuestionType` en `survey.py`).
- Usar `Mapped[T]` y `mapped_column()` de SQLAlchemy 2.x (estilo moderno). **Prohibido** mezclar con el estilo `Column()` antiguo.
- IDs: UUIDs como `String(36)` con `default=lambda: str(uuid4())`.
- Timestamps: `created_at` y `updated_at` con `server_default=func.now()`.

---

### 2.5 Infrastructure Layer — `app/db/` y `app/core/`

**Responsabilidad:** Configuración técnica de bajo nivel: sesión de BD, settings de entorno, seguridad JWT.

```
app/db/
├── base.py           # DeclarativeBase
└── session.py        # engine, SessionLocal, get_db()

app/core/
└── config.py         # Settings (pydantic-settings)
└── security.py       # hashing, JWT
```

**Reglas:**
- `get_db()` es el único punto de creación de sesiones. Nunca crear `SessionLocal()` fuera de aquí.
- `Settings` se instancia una sola vez como singleton en `core/config.py`.
- No hay lógica de negocio en esta capa.

---

## 3. Frontend — Capas de arquitectura (React + Vite)

El frontend sigue una arquitectura **Feature-First** con separación por responsabilidad.

```
src/
├── api/          # Cliente HTTP y tipos del contrato de la API
├── features/     # Módulos verticales por dominio de negocio
├── components/   # Componentes UI reutilizables (sin lógica de negocio)
├── hooks/        # Custom hooks reutilizables entre features
├── app/          # Configuración de router, providers globales
├── lib/          # Utilidades puras (formateo, helpers)
├── styles.css    # Design tokens y estilos globales
└── main.tsx      # Entry point
```

### 3.1 API Layer — `src/api/`

**Responsabilidad:** Encapsular toda comunicación HTTP con el backend. Es el único lugar donde se conoce la URL base de la API.

```
src/api/
├── client.ts     # instancia de axios/fetch con interceptores de auth
└── types.ts      # tipos TypeScript correspondientes a los schemas de la API
```

**Reglas:**
- **Nunca** hacer `fetch`/`axios` directamente en un componente o hook. Siempre a través de funciones definidas aquí.
- Los tipos en `types.ts` deben ser consistentes con los schemas Pydantic del backend. Son la fuente de verdad del contrato.
- Una función por endpoint. Nombrar como `getX`, `createX`, `updateX`, `deleteX`.
- El manejo de errores HTTP (401 → redirigir a login, etc.) va en los interceptores del cliente.

---

### 3.2 Features — `src/features/`

**Responsabilidad:** Módulos verticales auto-contenidos por dominio. Cada feature contiene todo lo necesario para su funcionamiento.

```
src/features/
├── auth/
├── dashboard/
├── surveys/
│   ├── survey-links-page.tsx
│   ├── survey-responses-page.tsx
│   └── survey-templates-page.tsx
└── public/
```

**Estructura interna sugerida para features complejas:**
```
features/surveys/
├── surveys-page.tsx          # página principal (conecta todo)
├── survey-form.tsx           # formulario de creación/edición
├── surveys-table.tsx         # componente específico de esta feature
├── use-surveys.ts            # hook de datos específico de esta feature
└── survey-api.ts             # llamadas a la API específicas de esta feature
```

**Reglas:**
- Las páginas (archivos `*-page.tsx`) son el punto de entrada de una feature. Se registran en el router.
- Los componentes dentro de una feature **pueden** ser usados solo por esa feature. Si un componente se necesita en dos features distintas, se mueve a `src/components/`.
- Las páginas leen datos via custom hooks; **no** hacen llamadas a la API directamente.
- El estado local de UI (modales abiertos, tab activo) vive en la página o componente donde se usa. No elevar a estado global a menos que sea genuinamente compartido.

---

### 3.3 Components — `src/components/`

**Responsabilidad:** Componentes UI puros y reutilizables sin lógica de negocio.

**Reglas:**
- Un componente en `src/components/` **no** conoce nada del dominio (no importa tipos de `surveys`, `dashboard`, etc.).
- Acepta todo su comportamiento y datos por props.
- Si necesita datos del backend para funcionar, no pertenece aquí → va en `features/`.

---

### 3.4 Hooks — `src/hooks/`

**Responsabilidad:** Custom hooks reutilizables entre múltiples features.

**Reglas:**
- Solo van aquí hooks que se usan en dos o más features.
- Hooks específicos de una feature van dentro de la feature misma.
- Nombres siempre con prefijo `use`.

---

## 4. Reglas transversales

### 4.1 Dirección de dependencias
```
API Route → Service → (Model + Schema)
Page/Feature → API Layer → Backend
```
Las dependencias **nunca** apuntan hacia arriba. Un modelo ORM no importa un servicio. Un servicio no importa un router.

### 4.2 Un punto de entrada por sesión de BD
En el backend, `get_db()` en `app/db/session.py` es el único lugar donde se crea una `Session`. Nunca instanciar `SessionLocal()` en otro lugar.

### 4.3 Sin lógica de negocio en los bordes
- **Backend:** Los routes y los modelos no tienen lógica de negocio. Todo va en los servicios.
- **Frontend:** Las páginas orquestan pero no procesan datos. Los hooks y la capa API se encargan.

### 4.4 Autorización siempre en el servicio (backend)
Las reglas de acceso por rol (`admin`, `supervisor`, `agent`) se aplican dentro del servicio correspondiente. El route solo verifica que el usuario esté autenticado.

---

## 5. Convenciones de código

### 5.1 Python (Backend)

| Aspecto | Convención |
|---|---|
| Estilo | PEP 8, `ruff` como linter/formatter |
| Imports | `from __future__ import annotations` al inicio de cada módulo |
| Tipado | Anotaciones de tipo en todas las funciones públicas. Usar `X \| None` en vez de `Optional[X]` |
| Nombres funciones | `snake_case`. Helpers privados con prefijo `_` |
| Nombres clases | `PascalCase` |
| Nombres archivos | `snake_case.py` |
| Strings | Preferir f-strings para interpolación |
| `Session` | Siempre inyectada como parámetro, nunca creada inline |
| Queries | Usar `select()` de SQLAlchemy 2.x. Evitar el estilo legado `db.query(Model)` |

### 5.2 TypeScript (Frontend)

| Aspecto | Convención |
|---|---|
| Estilo | ESLint + Prettier |
| Componentes | `PascalCase`, archivos `kebab-case.tsx` |
| Hooks | `camelCase` con prefijo `use`, archivos `use-nombre.ts` |
| Tipos | Preferir `interface` para objetos de dominio, `type` para aliases y uniones |
| Exports | Named exports para todo. Default export solo para páginas (compatibilidad con router) |
| `any` | **Prohibido**. Usar `unknown` cuando el tipo sea incierto |
| Async | Preferir `async/await` sobre `.then()/.catch()` |

---

## 6. Gestión de base de datos

### 6.1 Migraciones con Alembic

- **Toda** modificación al esquema de base de datos se hace mediante migraciones de Alembic.
- **Nunca** modificar tablas directamente en producción o desarrollo sin una migración.
- Flujo obligatorio al modificar un modelo ORM:
  1. Modificar el modelo en `app/models/`.
  2. Generar migración: `alembic -c apps/api/alembic.ini revision --autogenerate -m "descripcion_corta"`.
  3. Revisar el script generado en `alembic/versions/` antes de aplicarlo.
  4. Aplicar: `alembic -c apps/api/alembic.ini upgrade head`.

### 6.2 Convenciones de esquema

- Todas las tablas tienen `id` como UUID string (`String(36)`).
- Todas las tablas tienen `created_at`. Las que admiten edición también tienen `updated_at`.
- Columnas opcionales: `nullable=True` explícito.
- Índices en foreign keys y campos usados frecuentemente en `WHERE` o `JOIN`.

---

## 7. Testing

### 7.1 Backend

- Tests en `apps/api/tests/`.
- Framework: `pytest`.
- Configuración: `pytest.ini` en la raíz del monorepo.

**Qué testear:**
- **Service Layer:** tests unitarios con sesión de BD en memoria (SQLite) o mocks.
- **API Layer:** tests de integración con `TestClient` de FastAPI.
- No se testean modelos ORM en aislamiento (solo prueban SQLAlchemy, no nuestra lógica).

**Convenciones:**
- Archivos: `test_<nombre_del_modulo>.py`.
- Funciones: `test_<accion>_<condicion>_<resultado_esperado>`.
- Un test = una aserción principal (pueden haber aserciones de setup previas).

### 7.2 Frontend

- Framework: Vitest (incluido con Vite).
- Tests junto al archivo que prueban: `componente.test.tsx`.
- Testear hooks y lógica de transformación de datos. No testear detalles de implementación de UI.

---

## 8. Flujo de trabajo Git

### 8.1 Ramas

| Tipo | Patrón | Ejemplo |
|---|---|---|
| Feature | `feature/<descripcion>` | `feature/dashboard-filtros` |
| Bug fix | `fix/<descripcion>` | `fix/link-expiracion` |
| Hotfix | `hotfix/<descripcion>` | `hotfix/login-502` |
| Refactor | `refactor/<descripcion>` | `refactor/services-split` |

### 8.2 Commits

Formato: `tipo(scope): descripcion en imperativo`

| Tipo | Cuándo usarlo |
|---|---|
| `feat` | Nueva funcionalidad |
| `fix` | Corrección de bug |
| `refactor` | Cambio de código sin bug ni feature |
| `test` | Agregar o modificar tests |
| `docs` | Cambios en documentación |
| `chore` | Mantenimiento (deps, config) |
| `style` | Formato, lint (sin cambio de lógica) |

Ejemplos:
```
feat(dashboard): agregar filtro por supervisor
fix(public-survey): corregir redireccion tras envio de respuesta
refactor(services): extraer _apply_role_scope como funcion reutilizable
```

### 8.3 Pull Requests

- Toda feature o fix va en una rama separada y se integra via PR a `main`.
- El PR debe incluir una descripción de qué cambia y por qué.
- El código debe pasar linting y tests antes de mergear.

---

## Apéndice: ¿Dónde va cada cosa?

| Tengo que... | Lo pongo en... |
|---|---|
| Agregar un endpoint nuevo | `apps/api/app/api/routes/<dominio>.py` |
| Agregar lógica de negocio | `apps/api/app/services/<dominio>.py` |
| Agregar un campo a la BD | `apps/api/app/models/<modelo>.py` + migración Alembic |
| Agregar un tipo de respuesta API | `apps/api/app/schemas/<dominio>.py` |
| Agregar una página nueva | `apps/web/src/features/<feature>/<nombre>-page.tsx` |
| Agregar un componente reutilizable | `apps/web/src/components/` |
| Agregar un hook compartido | `apps/web/src/hooks/` |
| Agregar una función de llamada a la API | `apps/web/src/api/client.ts` o `src/features/<feature>/api.ts` |
| Agregar un tipo TypeScript del contrato | `apps/web/src/api/types.ts` |
| Configurar variable de entorno | `.env` (copiar de `.env.example`) — nunca comitear `.env` |
