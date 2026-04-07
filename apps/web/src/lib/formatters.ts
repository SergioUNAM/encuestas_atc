/**
 * Regla 3 del style guide: helpers centralizados para formatear datos.
 * Toda conversión de valores a texto visible para el usuario debe pasar
 * por funciones de este archivo, nunca con llamadas inline a Date/Intl.
 */

/** Formatea una fecha ISO a texto legible en español. Ej: "04 abr. 2026, 10:30". */
export function formatDateTime(iso: string): string {
  return new Date(iso).toLocaleString("es-MX", {
    day:    "2-digit",
    month:  "short",
    year:   "numeric",
    hour:   "2-digit",
    minute: "2-digit",
  });
}

/** Formatea solo la fecha, sin hora. Ej: "04 abr. 2026". */
export function formatDate(iso: string): string {
  return new Date(iso).toLocaleDateString("es-MX", {
    day:   "2-digit",
    month: "short",
    year:  "numeric",
  });
}
