/** Regla 6: componente extraído al superar el umbral de 2 apariciones. */
export function FieldError({ message }: { message?: string | null }) {
  if (!message) return null;
  return <p className="field-error">{message}</p>;
}
