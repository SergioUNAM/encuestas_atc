/**
 * Fuente única de verdad para labels visibles al usuario.
 * No usar valores crudos del modelo directamente en la UI.
 */

export const LINK_TYPE_LABELS: Record<string, string> = {
  open: "Para todos",
  unique: "Único",
};

export const ROLE_LABELS: Record<string, string> = {
  admin: "Administrador",
  viewer: "Consultor",
};

export const LINK_STATUS_LABELS: Record<string, string> = {
  pending: "Pendiente",
  responded: "Respondido",
  expired: "Expirado",
};
