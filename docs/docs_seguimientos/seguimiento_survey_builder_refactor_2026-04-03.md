# Seguimiento: refactor survey builder

- Fecha: 2026-04-03
- Estado general: En curso
- Objetivo: reenfocar el producto hacia un survey builder robusto con enlaces publicos y analitica, manteniendo una base preparada para futuras integraciones tipo CRM
- Regla del proceso: este archivo es la fuente unica de verdad del avance

## Alcance
- Incluye:
- limpiar el arbol actual con commits atomicos
- simplificar el dominio eliminando dependencias directas con agente, supervisor y jerarquias operativas
- conservar un nucleo estable para encuestas, links publicos, respuestas y analitica
- Excluye:
- diseno e implementacion de funcionalidades CRM
- nuevas integraciones externas

## Inventario de modulos
| Modulo | Rutas | Responsabilidad | Dependencias | Riesgo | Estado |
| --- | --- | --- | --- | --- | --- |
| Backend refactor tecnico pendiente | `apps/api/app/main.py`, `apps/api/app/api/`, `apps/api/app/services/`, `apps/api/app/domain/` | Separacion route/service, manejo de errores y enums de dominio | FastAPI, SQLAlchemy, schemas | Medio | Auditado |
| Frontend refactor tecnico pendiente | `apps/web/src/features/`, `apps/web/src/api/`, `apps/web/package.json` | Separacion page/hook/api, UX publica y hooks de datos | React, react-query, react-hook-form | Medio | Auditado |
| Dominio survey builder | `apps/api/app/models/`, `apps/api/app/schemas/`, `apps/api/app/services/`, `apps/web/src/api/types.ts`, `apps/web/src/features/` | Reducir el producto a encuestas, links publicos, respuestas y analitica | ORM, contratos API, UI | Alto | Terminado |
| UX de publicacion | `apps/web/src/features/dashboard/`, `apps/web/src/features/surveys/`, `apps/web/src/features/auth/`, `apps/web/src/components/` | Priorizar el lenguaje de encuesta y publicacion en el flujo principal | React, react-query, copy UI | Medio | Terminado |
| Seeds, tests y documentacion | `apps/api/tests/`, `apps/api/scripts/`, `README.md`, `ARCHITECTURE.md`, `apps/web/src/features/public/`, `apps/web/src/features/surveys/`, `apps/web/src/api/types.ts` | Mantener consistencia del sistema tras el reenfoque | Backend y frontend | Alto | Terminado |

## Orden propuesto
1. Backend refactor tecnico pendiente - limpiar el trabajo ya hecho en services y manejo de errores para reducir ruido antes del cambio de dominio.
2. Frontend refactor tecnico pendiente - consolidar hooks, clientes y tooling ya introducidos para dejar el arbol limpio.
3. Dominio survey builder - eliminar o simplificar agente, supervisor y acoplamientos operativos.
4. UX de publicacion - bajar el peso visual y conceptual de `version` para que el flujo principal sea crear encuesta y publicar link.
5. Seeds, tests y documentacion - alinear fixtures, seeds y docs al nuevo dominio.

## Modulo actual: Seeds, tests y documentacion
### Auditoria
- Hallazgo: la documentacion principal y los seeds demo siguen mezclando branding ATC, clientes demo, links unicos y contratos con `customer_name`, aunque la etapa activa ya es masiva y publica.
- Impacto: el repositorio transmite un modelo funcional distinto al que estamos construyendo y deja ruido en los contratos expuestos a frontend.
- Evidencia: `README.md`, `ARCHITECTURE.md`, `apps/api/scripts/seed_demo_survey_data.py`, `apps/api/app/schemas/survey.py`, `apps/api/app/services/response.py`, `apps/api/app/services/public_survey.py`, `apps/web/src/api/types.ts`.

### Plan propuesto
- Objetivo del modulo: alinear contratos, seeds y documentacion al survey builder de etapa 1, sin requisitos de cliente para el flujo principal.
- Cambios:
- renombrar contratos visibles de cliente a respondente o destinatario segun corresponda
- simplificar el seed demo a links publicos reutilizables con respuestas masivas
- retirar la ruta de `customers` de la superficie activa de la API
- reescribir README y arquitectura para reflejar el alcance actual
- Riesgos:
- dejar referencias internas o pruebas rotas si algun contrato de frontend sigue esperando `customer_name`
- Validaciones:
- `pytest apps/api/tests`
- `npm.cmd --prefix apps/web run lint`
- `npm.cmd --prefix apps/web run test`
- `npm.cmd --prefix apps/web run build`
- Criterios de aceptacion:
- los contratos visibles usan lenguaje consistente con respondentes y publicaciones publicas
- el seed demo genera solo datos utiles para encuestas masivas
- la documentacion principal describe el producto actual y no el modelo heredado

### Aprobacion del usuario
- Estado: Aprobado
- Nota: el usuario pidio continuar con el reenfoque del producto.

### Implementacion
- Cambios aplicados:
- Se renombro el contrato visible de respuestas a `respondent_name` y el de encuesta publica a `recipient_name`.
- Se ajustaron las vistas publica y de respuestas para dejar de hablar de cliente como requisito.
- Se retiro `customers` de la superficie activa registrada en FastAPI.
- Se reescribio el seed demo para generar solo links publicos reutilizables con respuestas simuladas.
- Se actualizaron README y ARCHITECTURE.md al alcance real del survey builder.
- Desviaciones frente al plan:
- Ninguna

### Validacion
- Automatizada:
- `pytest apps/api/tests` -> 8 passed
- `npm.cmd --prefix apps/web run lint` -> ok
- `npm.cmd --prefix apps/web run test` -> 5 passed
- `npm.cmd --prefix apps/web run build` -> ok
- Manual sugerida:
- Confirmar que la encuesta publica y la tabla de respuestas muestran respondentes sin asumir cliente vinculado.
- Pendiente:
- ninguno en este hito

### Cierre del modulo
- Estado: Terminado
- Commit: `928d623` - `refactor(core): align contracts with public survey flow`
- Siguiente paso: revisar riesgos residuales y decidir si conviene limpiar nombres internos como `template` en una fase posterior.

## Historial de hitos
- 2026-04-03 - Backend refactor tecnico pendiente - En curso - Se creo archivo de seguimiento y se definio el primer hito.
- 2026-04-03 - Backend refactor tecnico pendiente - Terminado - Commit `refactor(api): extract survey services and error handling` con `pytest apps/api/tests` en verde.
- 2026-04-03 - Frontend refactor tecnico pendiente - Terminado - Commit `refactor(web): split feature data hooks and tooling` con lint y tests frontend en verde.
- 2026-04-03 - Dominio survey builder - Terminado - Commit `refactor(domain): focus product on survey builder` con backend y frontend validados.
- 2026-04-03 - Dominio survey builder - Terminado - Commit `feat(surveys): create public links during survey setup` para crear encuesta y publicar link en un solo flujo.
- 2026-04-03 - UX de publicacion - Terminado - Commit `9d5cfe1` con copy y filtros alineados al lenguaje de encuesta + publicacion.
- 2026-04-03 - Seeds, tests y documentacion - Terminado - Commit `928d623` para alinear contratos, seeds y superficie activa al survey builder de etapa 1.
- 2026-04-03 - Capture de telefono - Terminado - Se agrego `respondent_phone` como dato estructurado en respuestas publicas, sin FK todavia, con backend y frontend validados.

## Riesgos residuales
- Persisten nombres internos como `template` y `version` en contratos y modelos; por ahora son aceptables si no contaminan la UX principal.
- Sigue existiendo el modelo `Customer` como extension de futuro CRM; no participa en el flujo principal, pero todavia forma parte del dominio interno.
- El telefono se guarda hoy como dato libre de respondente. Cuando llegue CRM convendra normalizar formato y mover la relacion a una entidad de telefonos por cliente.
