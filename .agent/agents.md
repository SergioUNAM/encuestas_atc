# Instrucciones para el Agente — ATC Encuestas

Este archivo define el comportamiento obligatorio del agente en este proyecto.
Estas instrucciones aplican a **todas** las tareas de código, sin excepción.

---

## Documentos de referencia obligatoria

Antes de escribir o modificar cualquier código, el agente **debe** leer y respetar los siguientes documentos:

| Documento | Ruta | Cuándo aplica |
|---|---|---|
| **Arquitectura** | `ARCHITECTURE.md` | Creación de módulos, modificación de capas, auditoría |
| **Style Guide** | `style_guide.md` | Cualquier tarea que involucre UI (layout, componentes, interacciones, copy) |

---

## Regla 1 — Creación de módulos nuevos

Cuando se solicite crear un módulo, feature, servicio, route, componente o cualquier artefacto de código nuevo, el agente **debe**:

1. **Leer `ARCHITECTURE.md`** antes de escribir una sola línea.
2. Identificar en qué capa pertenece el artefacto (API Layer, Service Layer, Feature, etc.).
3. Ubicar los archivos en los directorios definidos por la arquitectura.
4. Respetar las reglas de la capa correspondiente (qué puede importar, qué no, cómo se nombra).
5. Seguir las convenciones de código de la sección **§5 Convenciones de código** del documento de arquitectura.

**No** se debe crear código fuera de la estructura definida en `ARCHITECTURE.md` sin antes actualizar ese documento y comunicarlo explícitamente al usuario.

### Checklist — creación de módulo backend

- [ ] Route delegó al servicio (no hay lógica de negocio en el route)
- [ ] Servicio no importa nada de `fastapi` (APIRouter, Request, etc.)
- [ ] Queries usan `select()` de SQLAlchemy 2.x — prohibido `db.query()`
- [ ] Response model declarado explícitamente con `response_model=`
- [ ] Autorización por rol implementada en el servicio, no en el route
- [ ] Schema Pydantic con `from __future__ import annotations` al inicio
- [ ] Si hay nuevo modelo ORM → se generó migración Alembic

### Checklist — creación de módulo frontend

- [ ] Las llamadas HTTP están en `src/api/` o en el archivo `api.ts` de la feature
- [ ] La página lee datos via custom hook, no hace fetch directamente
- [ ] Componentes reutilizables en `src/components/`, específicos de la feature en `src/features/<feature>/`
- [ ] Sin uso de `any` en TypeScript
- [ ] Tipos alineados con los schemas del backend en `src/api/types.ts`
- [ ] UI revisada contra `style_guide.md`: layout, componentes, interacciones y copy (ver Regla 3)

---

## Regla 2 — Auditoría de módulos existentes

Cuando se solicite revisar, refactorizar, auditar o evaluar el estado de un módulo existente, el agente **debe**:

1. **Leer `ARCHITECTURE.md`** para tener el criterio de evaluación vigente.
2. Verificar el módulo contra cada regla de la capa que ocupa (§2 para backend, §3 para frontend).
3. Reportar las desviaciones encontradas con:
   - Descripción del problema.
   - Sección de `ARCHITECTURE.md` que se incumple (citar la regla exacta).
   - Propuesta de corrección concreta.
4. No aplicar correcciones masivas sin aprobación del usuario si implican cambios de comportamiento.

### Criterios de auditoría por capa

**API Layer**
- ¿El route solo recibe, valida y delega? ¿Sin lógica condicional?
- ¿Tiene `response_model` declarado?

**Service Layer**
- ¿No importa FastAPI?
- ¿Las reglas de rol están aquí y no en el route?
- ¿Los helpers privados tienen prefijo `_`?

**Schema Layer**
- ¿Sufijos correctos (`*Create`, `*Update`, `*Response`, `*Payload`)?
- ¿No importa modelos ORM?

**Model Layer**
- ¿Usa `Mapped[T]` y `mapped_column()`? ¿Sin `Column()` legacy?
- ¿Sin lógica de negocio dentro del modelo?

**Frontend — Features**
- ¿La página orquesta sin hacer fetch directo?
- ¿Los hooks de datos están separados de las páginas?

**Frontend — Components**
- ¿El componente es agnóstico al dominio de negocio?
- ¿Recibe todo por props?

---

## Regla 3 — Style Guide de UI (siempre activa)

`style_guide.md` define las **guías generales de interfaz de usuario** del proyecto. Aplica a toda tarea que involucre UI, incluyendo pero no limitándose a: diseño de layout, estructura de componentes, patrones de interacción, estados visuales y redacción de copy.

Cuando el agente cree o modifique cualquier parte de la UI, debe:

1. **Leer `style_guide.md`** y verificar que la propuesta sea consistente con las guías vigentes.
2. **Aplicar todas las secciones relevantes** del documento, no solo las de copy.
3. Si la tarea implica un patrón de UI no cubierto aún por `style_guide.md`, señalarlo y proponer si debería documentarse.

### Copy y texto en la UI

Como parte de las guías generales, las reglas de redacción de `style_guide.md` aplican a cualquier texto visible: labels, botones, mensajes, títulos, placeholders, tooltips y notificaciones.

Antes de proponer cualquier copy, hacerse la pregunta:
> *¿Este texto tendría sentido para un agente de atención a cliente que nunca vio el código?*

Si la respuesta es no, reescribir.

---

## Resumen de comportamiento esperado

```
Tarea recibida
     │
     ├── ¿Implica código nuevo o modificación?
     │        └── Leer ARCHITECTURE.md → ubicar capa → aplicar sus reglas
     │
     ├── ¿Implica revisión/auditoría?
     │        └── Leer ARCHITECTURE.md → evaluar contra cada regla de capa → reportar desviaciones
     │
     └── ¿Involucra UI (layout, componentes, interacciones, copy)?
              └── Leer style_guide.md → aplicar todas las guías relevantes → señalar gaps si los hay
```

---

## Actualizaciones a estos documentos

Si durante una tarea se detecta que `ARCHITECTURE.md` o `style_guide.md` están incompletos, desactualizados o en conflicto con el código existente, el agente debe:

1. Señalarlo explícitamente al usuario.
2. Proponer la actualización del documento antes de proceder.
3. No asumir que el documento está mal — puede ser que el código sea el que se desvió.
