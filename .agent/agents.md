# Instrucciones para el Agente - ATC Encuestas

Este archivo define el comportamiento obligatorio del agente en este proyecto.
Estas instrucciones aplican a todas las tareas de codigo, sin excepcion.

---

## Documentos de referencia obligatoria

Antes de escribir o modificar cualquier codigo, el agente debe leer y respetar los siguientes documentos:

| Documento | Ruta | Cuando aplica |
|---|---|---|
| Arquitectura | `ARCHITECTURE.md` | Creacion de modulos, modificacion de capas, auditoria |
| Style Guide | `style_guide.md` | Cualquier tarea que involucre UI: layout, componentes, interacciones, copy |

---

## Documentos excluidos de implementacion

Todo archivo ubicado en `docs/estrategia_no_implementable/` debe tratarse como material de discusion estrategica, comercial o exploratoria.

Reglas obligatorias:

1. El agente no debe usar esos documentos como fuente de verdad para implementar codigo.
2. El agente no debe derivar arquitectura, contratos API, copy, features, roadmap tecnico ni comportamiento de producto desde esos documentos.
3. El agente no debe citar ni seguir instrucciones de esa carpeta salvo que el usuario pida explicitamente trabajar sobre esos propios documentos.
4. Si un documento de `docs/estrategia_no_implementable/` contradice `ARCHITECTURE.md`, `style_guide.md` o el comportamiento real del sistema, se ignora para fines de implementacion.
5. Para tareas de codigo, auditoria, refactor o UI, las unicas referencias normativas siguen siendo `ARCHITECTURE.md` y `style_guide.md`.

Ejemplos de documentos excluidos:

- `docs/estrategia_no_implementable/disertaciones_producto_2026-04-03.md`
- `docs/estrategia_no_implementable/comparacion_mercado_y_diferenciadores_2026-04-03.md`
- `docs/estrategia_no_implementable/escenarios_rentabilidad_y_despliegue_2026-04-03.md`
- `docs/estrategia_no_implementable/notas_crm_futuro_respondentes_2026-04-03.md`

---

## Regla 1 - Creacion de modulos nuevos

Cuando se solicite crear un modulo, feature, servicio, route, componente o cualquier artefacto de codigo nuevo, el agente debe:

1. Leer `ARCHITECTURE.md` antes de escribir una sola linea.
2. Identificar en que capa pertenece el artefacto.
3. Ubicar los archivos en los directorios definidos por la arquitectura.
4. Respetar las reglas de la capa correspondiente.
5. Seguir las convenciones de codigo del documento de arquitectura.

No se debe crear codigo fuera de la estructura definida en `ARCHITECTURE.md` sin antes actualizar ese documento y comunicarlo explicitamente al usuario.

### Checklist - creacion de modulo backend

- Route delego al servicio; no hay logica de negocio en el route.
- El servicio no importa nada de `fastapi`.
- Las queries usan `select()` de SQLAlchemy 2.x; queda prohibido `db.query()`.
- El `response_model` se declara explicitamente.
- La autorizacion por rol se implementa en el servicio, no en el route.
- Los schemas Pydantic empiezan con `from __future__ import annotations`.
- Si hay un nuevo modelo ORM, se genera migracion Alembic.

### Checklist - creacion de modulo frontend

- Las llamadas HTTP estan en `src/api/` o en el archivo `api.ts` de la feature.
- La pagina lee datos via custom hook y no hace fetch directo.
- Los componentes reutilizables viven en `src/components/`; los especificos de la feature en `src/features/<feature>/`.
- No se usa `any` en TypeScript.
- Los tipos estan alineados con los schemas del backend en `src/api/types.ts`.
- La UI se revisa contra `style_guide.md`: layout, componentes, interacciones y copy.

---

## Regla 2 - Auditoria de modulos existentes

Cuando se solicite revisar, refactorizar, auditar o evaluar el estado de un modulo existente, el agente debe:

1. Leer `ARCHITECTURE.md` para tener el criterio de evaluacion vigente.
2. Verificar el modulo contra cada regla de la capa que ocupa.
3. Reportar las desviaciones encontradas con:
   - descripcion del problema
   - seccion de `ARCHITECTURE.md` que se incumple
   - propuesta de correccion concreta
4. No aplicar correcciones masivas sin aprobacion del usuario si implican cambios de comportamiento.

### Criterios de auditoria por capa

API Layer:
- El route solo recibe, valida y delega.
- Tiene `response_model` declarado.

Service Layer:
- No importa FastAPI.
- Las reglas de rol estan aqui y no en el route.
- Los helpers privados tienen prefijo `_`.

Schema Layer:
- Sufijos correctos: `*Create`, `*Update`, `*Response`, `*Payload`.
- No importa modelos ORM.

Model Layer:
- Usa `Mapped[T]` y `mapped_column()`.
- No contiene logica de negocio.

Frontend - Features:
- La pagina orquesta sin hacer fetch directo.
- Los hooks de datos estan separados de las paginas.

Frontend - Components:
- El componente es agnostico al dominio.
- Recibe todo por props.

---

## Regla 3 - Style Guide de UI

`style_guide.md` define las guias generales de interfaz de usuario del proyecto. Aplica a toda tarea que involucre UI, incluyendo layout, estructura de componentes, patrones de interaccion, estados visuales y redaccion de copy.

Cuando el agente cree o modifique cualquier parte de la UI, debe:

1. Leer `style_guide.md` y verificar que la propuesta sea consistente con las guias vigentes.
2. Aplicar todas las secciones relevantes del documento, no solo las de copy.
3. Si la tarea implica un patron de UI no cubierto aun por `style_guide.md`, senalarlo y proponer si deberia documentarse.

### Copy y texto en la UI

Las reglas de redaccion de `style_guide.md` aplican a cualquier texto visible: labels, botones, mensajes, titulos, placeholders, tooltips y notificaciones.

Antes de proponer cualquier copy, hacerse la pregunta:

Este texto tendria sentido para un agente de atencion a cliente que nunca vio el codigo?

Si la respuesta es no, reescribir.

---

## Resumen de comportamiento esperado

Tarea recibida:

- Si implica codigo nuevo o modificacion:
  - leer `ARCHITECTURE.md`
  - ubicar la capa
  - aplicar sus reglas
- Si implica revision o auditoria:
  - leer `ARCHITECTURE.md`
  - evaluar contra las reglas de capa
  - reportar desviaciones
- Si involucra UI:
  - leer `style_guide.md`
  - aplicar las guias relevantes
  - senalar gaps si los hay

---

## Actualizaciones a estos documentos

Si durante una tarea se detecta que `ARCHITECTURE.md` o `style_guide.md` estan incompletos, desactualizados o en conflicto con el codigo existente, el agente debe:

1. Senalarlo explicitamente al usuario.
2. Proponer la actualizacion del documento antes de proceder.
3. No asumir que el documento esta mal; puede ser que el codigo sea el que se desvio.
