# Style Guide

## Copy

### 1. No exponer en UI los terminos usados en el prompt o en la implementacion

La interfaz debe usar lenguaje natural y orientado a la tarea del usuario, no etiquetas internas ni terminos tecnicos que solo existen para pedirle algo al sistema.

Regla:

- Si un termino del prompt no aporta contexto real al usuario, no debe aparecer en la UI.

Ejemplo:

- Si internamente se pide "crear link abierto", en la UI debe mostrarse solo "Generar link" o "Copiar link".
- "Abierto" sobra si el usuario no necesita esa distincion para completar la tarea.

Criterio:

- Preferir textos cortos, directos y entendibles a la primera lectura.
- Nombrar la accion principal, no la implementacion.
- Evitar adjetivos redundantes cuando el contexto ya explica el comportamiento.

---

## DRY y Reutilizacion

### 2. Sin estilos inline — solo CSS de clase

`style={{}}` en JSX está prohibido salvo valores genuinamente dinámicos que provienen de datos (porcentajes, anchos calculados en runtime).

Regla: si el valor no cambia entre renders ni depende de datos externos, pertenece a CSS.

✅ Permitido:

```tsx
// El ancho viene de un dato de la API
<div style={{ width: `${item.percentage}%` }} />
```

❌ Prohibido:

```tsx
// Esto es un estilo estático — debe vivir en styles.css como clase
<p style={{ marginTop: 8, textAlign: "center" }} />
<div style={{ display: "flex", gap: 12, flexWrap: "wrap" }} />
```

---

### 3. Formateo de fechas — usar un helper centralizado

Toda conversión de fechas a texto visible para el usuario debe hacerse a través de un helper en `src/lib/` en lugar de llamadas inline a `Date` o `Intl`.

✅ Correcto:

```ts
// src/lib/formatters.ts
export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("es-MX", {
    day: "2-digit", month: "short", year: "numeric",
    hour: "2-digit", minute: "2-digit",
  });
}
```

```tsx
// En el componente
import { formatDateTime } from "../../lib/formatters";
<td>{formatDateTime(response.submitted_at)}</td>
```

❌ Prohibido:

```tsx
// Inline — locale y opciones duplicadas en cada archivo
{new Date(response.submitted_at).toLocaleString("es-MX")}
```

---

### 4. Query keys — constantes tipadas, no strings literales

Las query keys de React Query son el contrato entre escritura y invalidación de caché. Un typo silencia la invalidación sin lanzar error.

✅ Correcto:

```ts
// src/lib/query-keys.ts
export const QK = {
  templates: () => ["templates"] as const,
  links:     () => ["links"]     as const,
  responses: (search: string) => ["responses", search] as const,
  dashboard: (filters: object) => ["dashboard", filters] as const,
  surveys:   () => ["surveys"]   as const,
} as const;
```

```ts
queryKey: QK.templates()
void queryClient.invalidateQueries({ queryKey: QK.templates() })
```

❌ Prohibido:

```ts
queryKey: ["templates"]        // string literal sin tipado
queryKey: ["tmeplates"]        // typo silencioso
```

---

### 5. Rutas — constantes centralizadas, no strings literales

Toda navegacion programatica debe referenciar una constante, no un string.

✅ Correcto:

```ts
// src/lib/routes.ts
export const ROUTES = {
  templates: "/templates",
  results:   (surveyId: string, templateId: string) =>
               `/results?surveyId=${surveyId}&templateId=${templateId}`,
  responses: "/responses",
  survey:    (token: string) => `/s/${token}`,
} as const;
```

```tsx
navigate(ROUTES.templates)
navigate(ROUTES.results(survey.id, template.id))
```

❌ Prohibido:

```tsx
navigate("/templates")
navigate(`/results?surveyId=${id}&templateId=${tid}`)
```

---

### 6. Umbral de extracción de componentes — regla de las dos veces

Si un bloque JSX idéntico o casi idéntico aparece en **dos o más lugares**, debe extraerse como componente o helper de render.

Candidatos actuales ya centralizados:

- `LINK_TYPE_LABELS`, `ROLE_LABELS`, `STATUS_LABELS` → `src/lib/ui-labels.ts`

Candidatos que deben extraerse cuando aparezcan por segunda vez:

- Patrón skeleton (`skeleton-card` con tres líneas)
- Patrón de error de mutación (`mutation.error ? <p className="field-error">...`)
- Patrón de botón con estado de carga (`disabled={isPending}` + label condicional)

Umbral: **≥ 2 apariciones** disparan la extracción.

---

### 7. apiFetch solo en hooks — no en componentes de página

Las llamadas a `apiFetch` deben vivir en hooks (`use-*.ts`) o en funciones de API (`*-api.ts`), nunca directamente en componentes de página ni de layout.

Los componentes de página solo consumen hooks.

✅ Correcto:

```ts
// use-survey-responses.ts
export function useSurveyResponses(search: string) {
  return useQuery({ queryKey: QK.responses(search), queryFn: () => apiFetch(...) });
}
```

```tsx
// SurveyResponsesPage.tsx
const responsesQuery = useSurveyResponses(deferredSearch);
```

❌ Prohibido:

```tsx
// apiFetch inline dentro del componente de página
const responsesQuery = useQuery({
  queryKey: ["responses", search],
  queryFn: () => apiFetch<SurveyResponse[]>(`/responses?search=${search}`),
});
```

---

### 8. Labels dinámicos — siempre a través de ui-labels.ts

Cualquier valor de modelo que necesite traducción a texto visible para el usuario (roles, tipos de enlace, estados) debe agregarse a `src/lib/ui-labels.ts`.

Nunca mapear en el componente con condicionales inline o ternarios anidados.

✅ Correcto:

```ts
// ui-labels.ts
export const STATUS_LABELS: Record<string, string> = {
  draft:     "Borrador",
  published: "Publicada",
  archived:  "Archivada",
};
```

```tsx
{STATUS_LABELS[template.status] ?? template.status}
```

❌ Prohibido:

```tsx
{template.status === "draft"
  ? "Borrador"
  : template.status === "published"
  ? "Publicada"
  : "Archivada"}
```
