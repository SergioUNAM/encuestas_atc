# Survey Builder - Guia de Arquitectura y Convenciones

> Estado: vigente
> Fecha: Abril 2026

Este documento describe la arquitectura actual del producto. Si una decision nueva contradice estas reglas, el documento debe actualizarse antes de consolidar el cambio.

## Alcance del producto

El flujo activo del sistema esta enfocado en un survey builder:

- creacion de encuestas
- publicacion por link publico
- captura de respuestas
- analitica

No forman parte del flujo activo:

- agentes
- supervisores
- jerarquias operativas
- dependencias obligatorias con clientes o CRM

El sistema puede conservar extensiones internas para CRM futuro, pero la UX y la API principal no deben depender de esas entidades.

## Monorepo

```text
encuestas_telmovil/
|-- apps/
|   |-- api/
|   `-- web/
|-- infra/
|-- ARCHITECTURE.md
|-- README.md
`-- style_guide.md
```

Regla base: `api` y `web` son aplicaciones separadas que se comunican por HTTP. No hay logica compartida fuera del contrato de la API.

## Backend

El backend usa una separacion pragmatica por capas.

```text
routes -> services -> models/schemas
                \-> core/db
```

### Rutas activas

La superficie activa del producto debe concentrarse en:

- `auth`
- `surveys`
- `survey_templates`
- `survey_links`
- `public_surveys`
- `responses`
- `dashboard`

Si existen rutas de extensiones futuras, no deben contaminar el flujo principal ni la documentacion operativa de etapa 1.

### Reglas

- Las rutas validan request y delegan.
- La logica de negocio vive en `app/services/`.
- Los modelos ORM no contienen reglas de negocio.
- Los schemas Pydantic definen el contrato HTTP.
- La autorizacion se resuelve en servicios, no en rutas.
- `get_db()` es el unico punto de entrada para sesiones de base de datos.

### Modelado actual

El lenguaje de backend puede seguir usando conceptos internos como `template` y `version` si simplifican persistencia y trazabilidad. Pero la UX no debe exponerlos como concepto dominante; hacia el usuario hablamos de encuesta y publicacion.

## Frontend

El frontend usa un enfoque feature-first.

```text
src/
|-- api/
|-- app/
|-- components/
|-- features/
|-- hooks/
`-- main.tsx
```

### Reglas

- Las paginas viven en `features/*/*-page.tsx`.
- Las llamadas HTTP se encapsulan en la capa API o en helpers de feature.
- Los componentes reutilizables sin logica de negocio van en `src/components/`.
- Los hooks compartidos van en `src/hooks/`; los hooks especificos permanecen en su feature.
- No se hace `fetch` directo desde componentes.

### UX

La UX debe priorizar:

- crear encuesta
- generar link publico
- compartir
- revisar resultados

El copy debe evitar lenguaje heredado de call center o jerarquias operativas.

## Base de datos y migraciones

- Todo cambio de esquema pasa por Alembic.
- Los modelos se editan en `apps/api/app/models/`.
- Luego se genera y revisa la migracion.
- Nunca se modifica el esquema manualmente fuera de migraciones.

Flujo:

1. editar modelo
2. generar migracion
3. revisar script
4. aplicar `upgrade head`

## Testing

Backend:

- `pytest apps/api/tests`
- priorizar servicios y endpoints

Frontend:

- `npm.cmd --prefix apps/web run test`
- testear hooks, contratos y transformaciones clave

Antes de cerrar un hito:

- `npm.cmd --prefix apps/web run lint`
- `npm.cmd --prefix apps/web run build`

## Git

Commits pequeños, orientados a un solo hito.

Formato:

- `feat(scope): descripcion`
- `fix(scope): descripcion`
- `refactor(scope): descripcion`
- `docs(scope): descripcion`

Cada refactor debe dejar:

- arbol limpio
- validacion ejecutada
- seguimiento actualizado si el cambio pertenece a un hito en curso
