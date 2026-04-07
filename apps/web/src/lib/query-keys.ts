/**
 * Regla 4 del style guide: query keys tipadas.
 * Fuente única de verdad para todas las claves de React Query.
 * Usar siempre QK.xxx() en queryKey e invalidateQueries para evitar
 * typos que silencian la invalidación de caché sin lanzar error.
 */
export const QK = {
  templates:    ()                    => ["templates"]             as const,
  links:        ()                    => ["links"]                 as const,
  surveys:      ()                    => ["surveys"]               as const,
  responses:    (search: string)      => ["responses", search]     as const,
  dashboard:    (filters: unknown)    => ["dashboard", filters]    as const,
  publicSurvey: (token: string)       => ["public-survey", token]  as const,
} as const;
