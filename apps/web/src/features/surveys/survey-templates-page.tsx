import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useFieldArray, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { useNavigate } from "react-router-dom";
import { z } from "zod";

import { apiFetch } from "../../api/client";
import type { SurveyLink, SurveyTemplate } from "../../api/types";
import { QK } from "../../lib/query-keys";
import { ROUTES } from "../../lib/routes";
import { useAuth } from "../auth/use-auth";
import { FieldError } from "../../components/field-error";
import { SkeletonCard } from "../../components/skeleton-card";
import { createSurveyLink } from "./survey-links-api";
import {
  useCreateSurveyLink,
  useSurveyLinks,
  useSurveyTemplates,
  useUpdateSurveyLink,
} from "./use-survey-links";

const questionSchema = z.object({
  prompt: z.string().min(3, "La pregunta es obligatoria"),
  helper_text: z.string().optional(),
  type: z.enum(["scale", "single_choice", "text", "nps"]),
  is_required: z.boolean(),
  is_active: z.boolean(),
  display_order: z.number(),
  optionsText: z.string().optional(),
  min_value: z.number().nullable(),
  max_value: z.number().nullable(),
});

const templateSchema = z.object({
  name: z.string().min(3, "Nombre requerido"),
  description: z.string().optional(),
  is_active: z.boolean(),
  version: z.number(),
  questions: z.array(questionSchema).min(1, "Agrega al menos una pregunta"),
});

const linkSettingsSchema = z.object({
  interaction_reference: z.string().optional(),
  expires_at: z.string().optional(),
});

type TemplateForm = z.infer<typeof templateSchema>;
type LinkSettingsForm = z.infer<typeof linkSettingsSchema>;
type LinkConfigTarget = {
  template: SurveyTemplate;
  link: SurveyLink | null;
};
type LinkStateTone = "neutral" | "success" | "warning" | "danger";

const defaultQuestion = {
  prompt: "",
  helper_text: "",
  type: "scale" as const,
  is_required: true,
  is_active: true,
  display_order: 1,
  optionsText: "",
  min_value: 1,
  max_value: 5,
};

const serviceQualityPreset: TemplateForm = {
  name: "Encuesta de calidad del servicio",
  description:
    "Mide la experiencia despues de la atencion con CSAT, NPS y comentarios utiles.",
  is_active: true,
  version: 1,
  questions: [
    {
      prompt: "Como calificas la atencion recibida?",
      helper_text: "1 es muy mala y 5 es excelente.",
      type: "scale",
      is_required: true,
      is_active: true,
      display_order: 1,
      optionsText: "",
      min_value: 1,
      max_value: 5,
    },
    {
      prompt: "Que tan probable es que recomiendes nuestro servicio?",
      helper_text: "Usa una escala de 0 a 10.",
      type: "nps",
      is_required: true,
      is_active: true,
      display_order: 2,
      optionsText: "",
      min_value: 0,
      max_value: 10,
    },
    {
      prompt: "Tu solicitud quedo resuelta?",
      helper_text: "Ayuda a distinguir satisfaccion y resolucion.",
      type: "single_choice",
      is_required: true,
      is_active: true,
      display_order: 3,
      optionsText: "Si, Parcialmente, No",
      min_value: null,
      max_value: null,
    },
    {
      prompt: "Que podriamos mejorar?",
      helper_text: "Comentario opcional.",
      type: "text",
      is_required: false,
      is_active: true,
      display_order: 4,
      optionsText: "",
      min_value: null,
      max_value: null,
    },
  ],
};

function formatDateTimeLabel(value: string): string {
  return new Intl.DateTimeFormat("es-MX", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function toDatetimeLocalValue(value: string | null | undefined): string {
  if (!value) return "";
  const date = new Date(value);
  const offset = date.getTimezoneOffset();
  return new Date(date.getTime() - offset * 60_000).toISOString().slice(0, 16);
}

function getLinkState(
  link: SurveyLink | null,
): { label: string; detail: string; tone: LinkStateTone } {
  if (!link) {
    return {
      label: "Sin enlace",
      detail: "Genera o configura un enlace publico para compartir esta encuesta.",
      tone: "neutral",
    };
  }

  if (link.expires_at) {
    const expiresAt = new Date(link.expires_at);
    const msUntilExpiration = expiresAt.getTime() - Date.now();
    if (expiresAt.getTime() <= Date.now()) {
      return {
        label: "Expirado",
        detail: `Dejo de estar disponible el ${formatDateTimeLabel(link.expires_at)}.`,
        tone: "danger",
      };
    }

    if (msUntilExpiration <= 48 * 60 * 60 * 1000) {
      return {
        label: "Cierra pronto",
        detail: `Disponible hasta el ${formatDateTimeLabel(link.expires_at)}.`,
        tone: "warning",
      };
    }

    return {
      label: "Disponible",
      detail: `Disponible hasta el ${formatDateTimeLabel(link.expires_at)}.`,
      tone: "success",
    };
  }

  return {
    label: "Disponible",
    detail: "Activo sin fecha de cierre.",
    tone: "success",
  };
}

function getQuestionTypeLabel(type: SurveyTemplate["questions"][number]["type"]): string {
  if (type === "single_choice") return "Seleccion unica";
  if (type === "scale") return "Escala";
  if (type === "nps") return "NPS";
  return "Texto";
}

export function SurveyTemplatesPage() {
  const navigate = useNavigate();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [createdLink, setCreatedLink] = useState<SurveyLink | null>(null);
  const [previewTemplate, setPreviewTemplate] = useState<SurveyTemplate | null>(
    null,
  );
  const [linkConfigTarget, setLinkConfigTarget] =
    useState<LinkConfigTarget | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  function handleCopy(url: string, id: string) {
    navigator.clipboard.writeText(url).then(() => {
      setCopiedId(id);
      setTimeout(() => setCopiedId(null), 1500);
    });
  }

  const templatesQuery = useSurveyTemplates();
  const linksQuery = useSurveyLinks();

  const createTemplate = useMutation({
    mutationFn: async (values: TemplateForm) => {
      const template = await apiFetch<SurveyTemplate>("/survey-templates", {
        method: "POST",
        body: JSON.stringify({
          ...values,
          description: values.description || null,
          questions: values.questions.map((question, index) => ({
            prompt: question.prompt,
            helper_text: question.helper_text || null,
            type: question.type,
            is_required: question.is_required,
            is_active: question.is_active,
            display_order: index + 1,
            options:
              question.type === "single_choice"
                ? (question.optionsText
                    ?.split(",")
                    .map((option) => option.trim())
                    .filter(Boolean) ?? [])
                : null,
            min_value: question.type === "text" ? null : question.min_value,
            max_value: question.type === "text" ? null : question.max_value,
          })),
        }),
      });

      const link = await createSurveyLink({
        template_id: template.id,
      });

      return { template, link };
    },
    onSuccess: ({ link }) => {
      void queryClient.invalidateQueries({ queryKey: QK.templates() });
      void queryClient.invalidateQueries({ queryKey: QK.links() });
      setCreatedLink(link);
      reset();
    },
  });

  const createOpenLink = useCreateSurveyLink((link) => {
    setLinkConfigTarget(null);
    setCreatedLink(link);
  });
  const updateOpenLink = useUpdateSurveyLink(() => {
    setLinkConfigTarget(null);
  });

  const {
    register,
    control,
    handleSubmit,
    reset,
    watch,
    formState: { errors, isSubmitting },
  } = useForm<TemplateForm>({
    resolver: zodResolver(templateSchema),
    defaultValues: {
      name: "",
      description: "",
      is_active: true,
      version: 1,
      questions: [defaultQuestion],
    },
  });

  const linkForm = useForm<LinkSettingsForm>({
    resolver: zodResolver(linkSettingsSchema),
    defaultValues: {
      interaction_reference: "",
      expires_at: "",
    },
  });

  const { fields, append, remove } = useFieldArray({
    control,
    name: "questions",
  });
  const watchedQuestions = watch("questions");

  const onSubmit = handleSubmit(async (values) => {
    await createTemplate.mutateAsync(values);
  });

  const submitLinkSettings = linkForm.handleSubmit(async (values) => {
    if (!linkConfigTarget) return;

    const payload = {
      interaction_reference: values.interaction_reference || null,
      expires_at: values.expires_at || null,
    };

    if (linkConfigTarget.link) {
      await updateOpenLink.mutateAsync({
        linkId: linkConfigTarget.link.id,
        payload,
      });
      return;
    }

    await createOpenLink.mutateAsync({
      template_id: linkConfigTarget.template.id,
      ...payload,
    });
  });

  const canManage = user?.role === "admin";

  function getOpenLink(templateId: string): SurveyLink | null {
    return (
      linksQuery.data?.find(
        (link) => link.template_id === templateId && link.link_type === "open",
      ) ?? null
    );
  }

  function openLinkConfig(template: SurveyTemplate, link: SurveyLink | null) {
    setLinkConfigTarget({ template, link });
    linkForm.reset({
      interaction_reference: link?.interaction_reference ?? "",
      expires_at: toDatetimeLocalValue(link?.expires_at),
    });
  }

  function closeLinkConfig() {
    setLinkConfigTarget(null);
    linkForm.reset({
      interaction_reference: "",
      expires_at: "",
    });
  }

  return (
    <div className="page two-column">
      <section className="panel">
        <div className="section-heading">
          <h2>Encuestas disponibles</h2>
          <p className="muted">
            Consulta tus encuestas, revisa si el enlace esta activo y compartelo
            cuando lo necesites.
          </p>
        </div>

        <div className="stack">
          {templatesQuery.isLoading ? (
            Array.from({ length: 3 }).map((_, i) => (
              <SkeletonCard key={i} />
            ))
          ) : (
            <>
              {templatesQuery.data?.map((template) => {
                const openLink = getOpenLink(template.id);
                const linkState = getLinkState(openLink);

                return (
                  <article key={template.id} className="subpanel">
                    <div className="template-header">
                      <div>
                        <strong>{template.name}</strong>
                        <p className="muted">
                          {template.description ||
                            "Encuesta lista para compartir y revisar resultados."}
                        </p>
                      </div>
                      <span className={`badge badge-${linkState.tone}`}>
                        {linkState.label}
                      </span>
                    </div>

                    <p className="muted status-summary">{linkState.detail}</p>

                    <div className="template-actions">
                      <button
                        type="button"
                        className="ghost-button"
                        onClick={() => setPreviewTemplate(template)}
                      >
                        Previsualizar
                      </button>
                      <button
                        type="button"
                        className="ghost-button"
                        onClick={() =>
                          navigate(
                            ROUTES.results(template.survey_id, template.id),
                          )
                        }
                      >
                        Ver resultados
                      </button>
                      <button
                        type="button"
                        className="ghost-button"
                        disabled={!template.is_active || !canManage}
                        onClick={() => openLinkConfig(template, openLink)}
                      >
                        {openLink ? "Configurar enlace" : "Generar enlace"}
                      </button>
                      {openLink ? (
                        <button
                          type="button"
                          className="primary-button"
                          onClick={() => handleCopy(openLink.url, template.id)}
                        >
                          {copiedId === template.id ? "✓ Copiado" : "Copiar enlace"}
                        </button>
                      ) : null}
                    </div>

                    <div className="link-box">
                      <p className="muted">
                        {openLink
                          ? "Enlace disponible para compartir"
                          : "Todavia no hay un enlace público para esta encuesta"}
                      </p>
                      {openLink ? (
                        <a
                          href={openLink.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-link"
                        >
                          {openLink.url}
                        </a>
                      ) : (
                        <p className="muted">
                          Abre la configuracion del enlace para dejarla disponible.
                        </p>
                      )}
                    </div>
                  </article>
                );
              })}
              {!templatesQuery.data?.length ? (
                <div className="empty-state">
                  <svg width="40" height="40" viewBox="0 0 40 40" fill="none" aria-hidden="true">
                    <rect x="4" y="4" width="32" height="32" rx="8" stroke="currentColor" strokeWidth="1.5" strokeDasharray="4 3"/>
                    <path d="M20 13v14M13 20h14" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
                  </svg>
                  <strong>Aún no hay encuestas</strong>
                  <p>Crea tu primera encuesta usando el formulario a la derecha.</p>
                </div>
              ) : null}
            </>
          )}
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2>Nueva encuesta</h2>
          <p className="muted">
            Crea una encuesta y genera su enlace en el mismo flujo.
          </p>
        </div>

        {!canManage ? (
          <p>Tu perfil solo puede consultar las encuestas disponibles.</p>
        ) : (
          <form className="stack" onSubmit={onSubmit}>
            <div className="inline-grid">
              <button
                type="button"
                className="ghost-button"
                onClick={() => {
                  setCreatedLink(null);
                  reset(serviceQualityPreset);
                }}
              >
                Usar encuesta sugerida
              </button>
              <button
                type="button"
                className="ghost-button"
                onClick={() => {
                  setCreatedLink(null);
                  reset({
                    name: "",
                    description: "",
                    is_active: true,
                    version: 1,
                    questions: [defaultQuestion],
                  });
                }}
              >
                Crear desde cero
              </button>
            </div>
            <p className="muted">
              La encuesta sugerida ya incluye preguntas listas para compartir.
            </p>
            {createdLink ? (
              <div className="link-box">
                <p className="muted">Tu enlace está listo</p>
                <a
                  href={createdLink.url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-link"
                >
                  {createdLink.url}
                </a>
                <div className="template-actions">
                  <button
                    type="button"
                    className="primary-button"
                    onClick={() => handleCopy(createdLink.url, "created")}
                  >
                    {copiedId === "created" ? "✓ Copiado" : "Copiar enlace"}
                  </button>
                </div>
              </div>
            ) : null}
            <label>
              Nombre
              <input
                {...register("name")}
                placeholder="Encuesta de satisfaccion del servicio"
              />
              {errors.name ? (
                <span className="field-error">{errors.name.message}</span>
              ) : null}
            </label>

            <label>
              Descripcion
              <textarea
                {...register("description")}
                rows={3}
                placeholder="Que quieres medir con esta encuesta"
              />
            </label>

            {fields.map((field, index) => {
              const currentType = watchedQuestions?.[index]?.type;

              return (
                <article key={field.id} className="subpanel">
                  <div className="template-header">
                    <strong>Pregunta {index + 1}</strong>
                    {fields.length > 1 ? (
                      <button
                        type="button"
                        className="ghost-button"
                        onClick={() => remove(index)}
                      >
                        Quitar
                      </button>
                    ) : null}
                  </div>

                  <label>
                    Pregunta
                    <input {...register(`questions.${index}.prompt`)} />
                  </label>

                  <label>
                    Ayuda breve
                    <input {...register(`questions.${index}.helper_text`)} />
                  </label>

                  <label>
                    Tipo
                    <select {...register(`questions.${index}.type`)}>
                      <option value="scale">Escala</option>
                      <option value="single_choice">Seleccion unica</option>
                      <option value="text">Texto</option>
                      <option value="nps">NPS</option>
                    </select>
                  </label>

                  {currentType === "single_choice" ? (
                    <label>
                      Opciones
                      <input
                        {...register(`questions.${index}.optionsText`)}
                        placeholder="Excelente, Buena, Regular"
                      />
                    </label>
                  ) : null}

                  {currentType !== "text" ? (
                    <div className="inline-grid">
                      <label>
                        Valor mínimo
                        <input
                          {...register(`questions.${index}.min_value`, {
                            valueAsNumber: true,
                          })}
                          type="number"
                          placeholder="ej. 1"
                        />
                      </label>
                      <label>
                        Valor máximo
                        <input
                          {...register(`questions.${index}.max_value`, {
                            valueAsNumber: true,
                          })}
                          type="number"
                          placeholder="ej. 5"
                        />
                      </label>
                    </div>
                  ) : null}
                </article>
              );
            })}

            <button
              type="button"
              className="ghost-button"
              onClick={() =>
                append({
                  ...defaultQuestion,
                  display_order: fields.length + 1,
                })
              }
            >
              Agregar pregunta
            </button>

            {errors.questions ? (
              <FieldError message={errors.questions.message as string} />
            ) : null}
            <FieldError message={createTemplate.error?.message} />

            <button
              type="submit"
              className="primary-button"
              disabled={isSubmitting || createTemplate.isPending}
            >
              {createTemplate.isPending
                ? "Creando encuesta..."
                : "Crear encuesta y generar enlace"}
            </button>
          </form>
        )}
      </section>

      {previewTemplate ? (
        <div
          className="modal-backdrop"
          role="presentation"
          onClick={() => setPreviewTemplate(null)}
        >
          <section
            className="modal-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="survey-preview-title"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="section-heading">
              <div>
                <p className="eyebrow">Previsualizacion</p>
                <h3 id="survey-preview-title">{previewTemplate.name}</h3>
                <p className="muted">
                  {previewTemplate.description ||
                    "Encuesta sin descripcion adicional."}
                </p>
              </div>
              <button
                type="button"
                className="ghost-button"
                onClick={() => setPreviewTemplate(null)}
              >
                Cerrar
              </button>
            </div>

            <div className="preview-meta">
              <span className="badge">
                {previewTemplate.questions.length} preguntas
              </span>
              <span className="badge">
                {previewTemplate.is_active ? "Activa" : "Inactiva"}
              </span>
            </div>

            <div className="stack">
              {previewTemplate.questions.map((question) => (
                <article key={question.id} className="subpanel preview-question">
                  <div className="template-header">
                    <div>
                      <strong>
                        {question.display_order}. {question.prompt}
                      </strong>
                      {question.helper_text ? (
                        <p className="muted">{question.helper_text}</p>
                      ) : null}
                    </div>
                    <span className="badge">
                      {getQuestionTypeLabel(question.type)}
                    </span>
                  </div>

                  {question.options?.length ? (
                    <p className="muted">
                      Opciones: {question.options.join(", ")}
                    </p>
                  ) : null}

                  {question.type !== "text" ? (
                    <p className="muted">
                      Rango: {question.min_value ?? 0} - {question.max_value ?? 0}
                    </p>
                  ) : null}
                </article>
              ))}
            </div>
          </section>
        </div>
      ) : null}

      {linkConfigTarget ? (
        <div
          className="modal-backdrop"
          role="presentation"
          onClick={closeLinkConfig}
        >
          <section
            className="modal-card"
            role="dialog"
            aria-modal="true"
            aria-labelledby="survey-link-title"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="section-heading">
              <div>
                <p className="eyebrow">Enlace público</p>
                <h3 id="survey-link-title">{linkConfigTarget.template.name}</h3>
                <p className="muted">
                  Configura el enlace publico sin salir del panel de encuestas.
                </p>
              </div>
              <button
                type="button"
                className="ghost-button"
                onClick={closeLinkConfig}
              >
                Cerrar
              </button>
            </div>

            <div className="preview-meta">
              <span
                className={`badge badge-${getLinkState(linkConfigTarget.link).tone}`}
              >
                {getLinkState(linkConfigTarget.link).label}
              </span>
            </div>

            <form className="stack" onSubmit={submitLinkSettings}>
              {linkConfigTarget.link ? (
                <div className="link-box">
                  <p className="muted">Enlace actual</p>
                  <a
                    href={linkConfigTarget.link.url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-link"
                  >
                    {linkConfigTarget.link.url}
                  </a>
                </div>
              ) : null}

              <label>
                Referencia interna
                <input
                  {...linkForm.register("interaction_reference")}
                  placeholder="CSAT-Q2-2026"
                />
              </label>

              <label>
                Fecha de cierre
                <input
                  {...linkForm.register("expires_at")}
                  type="datetime-local"
                />
              </label>

              <p className="muted">
                Si dejas la fecha vacia, el enlace quedara disponible sin cierre
                automatico.
              </p>

              {createOpenLink.error ? (
                <p className="field-error">{createOpenLink.error.message}</p>
              ) : null}
              {updateOpenLink.error ? (
                <p className="field-error">{updateOpenLink.error.message}</p>
              ) : null}

              <div className="template-actions">
                <button
                  type="submit"
                  className="primary-button"
                  disabled={createOpenLink.isPending || updateOpenLink.isPending}
                >
                  {createOpenLink.isPending || updateOpenLink.isPending
                    ? "Guardando..."
                    : linkConfigTarget.link
                      ? "Guardar cambios"
                      : "Generar enlace"}
                </button>
                <button
                  type="button"
                  className="ghost-button"
                  onClick={closeLinkConfig}
                >
                  Cancelar
                </button>
              </div>
            </form>
          </section>
        </div>
      ) : null}
    </div>
  );
}
