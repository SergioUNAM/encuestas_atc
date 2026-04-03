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
| Dominio survey builder | `apps/api/app/models/`, `apps/api/app/schemas/`, `apps/api/app/services/`, `apps/web/src/api/types.ts`, `apps/web/src/features/` | Reducir el producto a encuestas, links publicos, respuestas y analitica | ORM, contratos API, UI | Alto | Pendiente |
| Seeds, tests y documentacion | `apps/api/tests/`, `apps/api/scripts/`, `README.md`, `ARCHITECTURE.md` | Mantener consistencia del sistema tras el reenfoque | Backend y frontend | Alto | Pendiente |

## Orden propuesto
1. Backend refactor tecnico pendiente - limpiar el trabajo ya hecho en services y manejo de errores para reducir ruido antes del cambio de dominio.
2. Frontend refactor tecnico pendiente - consolidar hooks, clientes y tooling ya introducidos para dejar el arbol limpio.
3. Dominio survey builder - eliminar o simplificar agente, supervisor y acoplamientos operativos.
4. Seeds, tests y documentacion - alinear fixtures, seeds y docs al nuevo dominio.

## Modulo actual: Dominio survey builder
### Auditoria
- Hallazgo: el sistema sigue modelado alrededor de `admin`, `supervisor` y `agent`, con impacto directo en modelos, permisos, dashboard, seeds, respuestas y copy de UI.
- Impacto: aunque la arquitectura ya esta separada por capas, el producto sigue respondiendo a una operacion de ATC y no a un survey builder enfocado.
- Evidencia: referencias activas a `agent` y `supervisor` en `apps/api/app/models/user.py`, `apps/api/app/services/dashboard.py`, `apps/api/app/services/response.py`, `apps/api/app/services/survey_link.py`, `apps/api/tests/`, `apps/web/src/api/types.ts` y vistas de dashboard/respuestas.

### Plan propuesto
- Objetivo del modulo: reducir el dominio a encuestas, enlaces publicos, respuestas y analitica, manteniendo puntos de extension futuros para CRM.
- Cambios:
- redefinir el modelo funcional minimo del producto
- eliminar dependencias de supervisor/agente en backend, tests y seeds
- simplificar tipos, vistas y copy del frontend
- actualizar documentacion para el nuevo alcance
- Riesgos:
- el dashboard y los seeds actuales pueden perder metricas o escenarios que dependian de jerarquia operativa
- Validaciones:
- `pytest apps/api/tests`
- `npm.cmd --prefix apps/web run lint`
- `npm.cmd --prefix apps/web run test`
- Criterios de aceptacion:
- no quedan referencias activas a `agent` o `supervisor` en el flujo principal del producto
- la aplicacion funciona como survey builder con links publicos y analitica

### Aprobacion del usuario
- Estado: Aprobado
- Nota: el usuario autorizo iniciar el refactor y pidio limpiar primero el arbol con commits atomicos.

### Implementacion
- Cambios aplicados:
- Se extrajeron hooks y API helpers por feature en frontend.
- Se agrego tooling base de `eslint`, `prettier` y `vitest`.
- Se mejoro la separacion entre auth context, hooks de dashboard, links y encuesta publica.
- Se simplifico el producto a un flujo centrado en encuestas, links publicos, respuestas y analitica.
- Se eliminaron seeds y fixtures de `supervisor` y `agent` del flujo principal.
- Se sustituyo la analitica por agente por desglose de estados y tipos de enlace.
- Se removio `supervisor_id` del modelo activo y se agrego una migracion para limpiar la jerarquia en base de datos.
- Desviaciones frente al plan:
- Ninguna

### Validacion
- Automatizada:
- `npm.cmd --prefix apps/web run lint` -> ok
- `npm.cmd --prefix apps/web run test` -> 5 passed
- `npm.cmd --prefix apps/web run build` -> ok
- `pytest apps/api/tests` -> 7 passed
- Manual sugerida:
- Revisar que login, dashboard, creacion de links y encuesta publica sigan navegando bien tras el cambio estructural.
- Pendiente:
- crear el commit atomico del dominio survey builder

### Cierre del modulo
- Estado: Listo para commit
- Commit:
- Siguiente paso: fijar en git la limpieza del dominio survey builder y luego revisar riesgos residuales.

## Historial de hitos
- 2026-04-03 - Backend refactor tecnico pendiente - En curso - Se creo archivo de seguimiento y se definio el primer hito.
- 2026-04-03 - Backend refactor tecnico pendiente - Terminado - Commit `refactor(api): extract survey services and error handling` con `pytest apps/api/tests` en verde.
- 2026-04-03 - Frontend refactor tecnico pendiente - Terminado - Commit `refactor(web): split feature data hooks and tooling` con lint y tests frontend en verde.

## Riesgos residuales
- El dominio actual sigue anclado a roles operativos en modelos, servicios, seeds y UI.
- Hay cambios locales previos no comiteados; cualquier refactor nuevo debe evitar mezclar responsabilidades.
