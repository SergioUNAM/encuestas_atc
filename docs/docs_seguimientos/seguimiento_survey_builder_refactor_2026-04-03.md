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
| UX de publicacion | `apps/web/src/features/dashboard/`, `apps/web/src/features/surveys/`, `apps/web/src/features/auth/`, `apps/web/src/components/` | Priorizar el lenguaje de encuesta y publicacion en el flujo principal | React, react-query, copy UI | Medio | En curso |
| Seeds, tests y documentacion | `apps/api/tests/`, `apps/api/scripts/`, `README.md`, `ARCHITECTURE.md` | Mantener consistencia del sistema tras el reenfoque | Backend y frontend | Alto | En progreso |

## Orden propuesto
1. Backend refactor tecnico pendiente - limpiar el trabajo ya hecho en services y manejo de errores para reducir ruido antes del cambio de dominio.
2. Frontend refactor tecnico pendiente - consolidar hooks, clientes y tooling ya introducidos para dejar el arbol limpio.
3. Dominio survey builder - eliminar o simplificar agente, supervisor y acoplamientos operativos.
4. UX de publicacion - bajar el peso visual y conceptual de `version` para que el flujo principal sea crear encuesta y publicar link.
5. Seeds, tests y documentacion - alinear fixtures, seeds y docs al nuevo dominio.

## Modulo actual: UX de publicacion
### Auditoria
- Hallazgo: aunque el flujo principal ya crea una encuesta y genera un link publico, la UX visible sigue hablando de `versiones` en login, dashboard y selectores.
- Impacto: el producto se percibe como una herramienta interna de configuracion en vez de un survey builder con encuestas publicadas y links compartibles.
- Evidencia: copy visible en `apps/web/src/features/auth/login-page.tsx`, `apps/web/src/features/dashboard/dashboard-page.tsx`, `apps/web/src/features/surveys/survey-links-page.tsx` y `apps/web/src/features/surveys/survey-templates-page.tsx`.

### Plan propuesto
- Objetivo del modulo: hacer que la UX hable primero de encuestas y publicaciones, dejando `version` como detalle secundario del backend.
- Cambios:
- ajustar copy y etiquetas del flujo de login, dashboard, encuestas y links
- reflejar el hito en el seguimiento para dejar trazabilidad del reenfoque UX
- Riesgos:
- que el dashboard y la gestion de links sigan exponiendo `version` como concepto dominante si se omite algun punto visible
- Validaciones:
- `npm.cmd --prefix apps/web run lint`
- `npm.cmd --prefix apps/web run test`
- `npm.cmd --prefix apps/web run build`
- Criterios de aceptacion:
- la UX visible prioriza encuesta + publicacion + link publico
- `version` solo queda como dato secundario donde aporta contexto

### Aprobacion del usuario
- Estado: Aprobado
- Nota: el usuario pidio continuar con el flujo principal de creacion de encuesta y link publico masivo.

### Implementacion
- Cambios aplicados:
- Se reemplazo el lenguaje visible de `version` por `publicacion` en dashboard, selectores de links y tarjetas de encuestas.
- Se ajusto el hero de login y la encuesta sugerida para reforzar el flujo de encuesta + publicacion + link publico.
- Se actualizo el seguimiento para separar este hito UX del refactor de dominio ya consolidado.
- Desviaciones frente al plan:
- Ninguna

### Validacion
- Automatizada:
- `pytest apps/api/tests` -> 8 passed
- `npm.cmd --prefix apps/web run lint` -> ok
- `npm.cmd --prefix apps/web run test` -> 5 passed
- `npm.cmd --prefix apps/web run build` -> ok
- Manual sugerida:
- Validar visualmente que el dashboard, la creacion de encuestas y la gestion de links prioricen la idea de publicacion.
- Pendiente:
- crear el commit atomico del hito de UX de publicacion

### Cierre del modulo
- Estado: Listo para commit
- Commit: propuesto `refactor(ux): prioritize survey publishing language`
- Siguiente paso: fijar el hito en git y continuar con seeds y documentacion residual.

## Historial de hitos
- 2026-04-03 - Backend refactor tecnico pendiente - En curso - Se creo archivo de seguimiento y se definio el primer hito.
- 2026-04-03 - Backend refactor tecnico pendiente - Terminado - Commit `refactor(api): extract survey services and error handling` con `pytest apps/api/tests` en verde.
- 2026-04-03 - Frontend refactor tecnico pendiente - Terminado - Commit `refactor(web): split feature data hooks and tooling` con lint y tests frontend en verde.
- 2026-04-03 - Dominio survey builder - Terminado - Commit `refactor(domain): focus product on survey builder` con backend y frontend validados.
- 2026-04-03 - Dominio survey builder - Terminado - Commit `feat(surveys): create public links during survey setup` para crear encuesta y publicar link en un solo flujo.
- 2026-04-03 - UX de publicacion - Listo para commit - Copy y filtros alineados al lenguaje de encuesta + publicacion con validaciones en verde.

## Riesgos residuales
- Persisten nombres internos como `template` y `version` en contratos y modelos; por ahora son aceptables si no contaminan la UX principal.
- Falta cerrar el alineamiento final de seeds y documentacion para que el mensaje del producto sea uniforme.
