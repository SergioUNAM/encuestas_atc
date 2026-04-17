/**
 * Regla 5 del style guide: rutas centralizadas.
 * Toda navegación programática debe referenciar ROUTES, nunca un string literal.
 * Las definiciones del router (router.tsx) son la fuente de verdad de las rutas —
 * este archivo las refleja para que los componentes no dependan de strings hardcodeados.
 */
export const ROUTES = {
  templates: "/templates",
  responses: "/responses",
  results: (surveyId: string, templateId: string) =>
    `/results?surveyId=${surveyId}&templateId=${templateId}`,
  survey: (token: string) => `/s/${token}`,
};
