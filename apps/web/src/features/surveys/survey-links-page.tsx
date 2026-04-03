import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

import {
  useCreateSurveyLink,
  useSurveyLinks,
  useSurveyTemplates,
} from "./use-survey-links";

const linkSchema = z.object({
  template_id: z.string().min(1, "Selecciona una encuesta"),
  interaction_reference: z.string().optional(),
  expires_at: z.string().optional(),
});

type LinkForm = z.infer<typeof linkSchema>;

const statusLabels: Record<string, string> = {
  pending: "Pendiente",
  responded: "Respondido",
  expired: "Expirado",
};

const linkTypeLabels: Record<string, string> = {
  open: "Masivo",
  unique: "Individual",
};

export function SurveyLinksPage() {
  const templatesQuery = useSurveyTemplates();
  const linksQuery = useSurveyLinks();

  const linkForm = useForm<LinkForm>({
    resolver: zodResolver(linkSchema),
    defaultValues: {
      template_id: "",
      interaction_reference: "",
      expires_at: "",
    },
  });

  const createLink = useCreateSurveyLink(() =>
    linkForm.reset({
      template_id: "",
      interaction_reference: "",
      expires_at: "",
    }),
  );

  return (
    <div className="page two-column">
      <section className="panel stack">
        <div className="section-heading">
          <h2>Generar enlace</h2>
          <p className="muted">
            Crea un enlace para compartir tu encuesta.
          </p>
        </div>

        <form
          className="stack"
          onSubmit={linkForm.handleSubmit(async (values) =>
            createLink.mutateAsync(values),
          )}
        >
          <label>
            Encuesta
            <select {...linkForm.register("template_id")}>
              <option value="">Selecciona</option>
              {templatesQuery.data?.map((template) => (
                <option key={template.id} value={template.id}>
                  {template.name} - Version {template.version}
                </option>
              ))}
            </select>
          </label>

          <label>
            Referencia interna
            <input
              {...linkForm.register("interaction_reference")}
              placeholder="CSAT-Q2-2026"
            />
          </label>

          <label>
            Fecha de cierre
            <input {...linkForm.register("expires_at")} type="datetime-local" />
          </label>

          {createLink.error ? (
            <p className="field-error">{createLink.error.message}</p>
          ) : null}

          <button
            type="submit"
            className="primary-button"
            disabled={createLink.isPending}
          >
            {createLink.isPending ? "Generando..." : "Generar enlace"}
          </button>
        </form>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2>Enlaces recientes</h2>
          <p className="muted">
            Consulta los enlaces creados y vuelve a copiarlos cuando lo
            necesites.
          </p>
        </div>

        <div className="stack">
          {linksQuery.data?.map((link) => (
            <article key={link.id} className="subpanel">
              <div className="template-header">
                <div>
                  <strong>
                    {link.interaction_reference || "Enlace sin referencia"}
                  </strong>
                  <p className="muted">
                    {new Date(link.created_at).toLocaleString("es-MX")} -{" "}
                    {linkTypeLabels[link.link_type] ?? link.link_type} -{" "}
                    {statusLabels[link.status] ?? link.status}
                  </p>
                </div>
                <button
                  type="button"
                  className="ghost-button"
                  onClick={() => navigator.clipboard.writeText(link.url)}
                >
                  Copiar
                </button>
              </div>
              <a
                href={link.url}
                target="_blank"
                rel="noreferrer"
                className="inline-link"
              >
                {link.url}
              </a>
            </article>
          ))}
          {!linksQuery.data?.length ? <p>Aun no hay enlaces creados.</p> : null}
        </div>
      </section>
    </div>
  );
}
