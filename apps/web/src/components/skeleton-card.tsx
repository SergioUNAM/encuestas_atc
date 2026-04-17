/** Regla 6: componente extraído al superar el umbral de 2 apariciones. */
export function SkeletonCard() {
  return (
    <article className="subpanel skeleton-card">
      <div className="skeleton skeleton-line wide" />
      <div className="skeleton skeleton-line narrow" />
      <div className="skeleton skeleton-block" />
    </article>
  );
}
