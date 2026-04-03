import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useFieldArray, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

import { apiFetch } from "../../api/client";
import type { SurveyLink, SurveyTemplate } from "../../api/types";
import { useAuth } from "../auth/use-auth";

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

type TemplateForm = z.infer<typeof templateSchema>;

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
    "Mide la experiencia después de la atención con CSAT, NPS y comentarios accionables.",
  is_active: true,
  version: 1,
  questions: [
    {
      prompt: "¿Como calificas la atencion recibida?",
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
      prompt: "¿Que tan probable es que recomiendes nuestro servicio?",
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
      prompt: "¿Tu solicitud quedo resuelta?",
      helper_text: "Ayuda a distinguir satisfacción y resolución.",
      type: "single_choice",
      is_required: true,
      is_active: true,
      display_order: 3,
      optionsText: "Si, Parcialmente, No",
      min_value: null,
      max_value: null,
    },
    {
      prompt: "¿Que podriamos mejorar?",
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

export function SurveyTemplatesPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [createdLink, setCreatedLink] = useState<SurveyLink | null>(null);

  const templatesQuery = useQuery({
    queryKey: ["templates"],
    queryFn: () => apiFetch<SurveyTemplate[]>("/survey-templates"),
  });
  const linksQuery = useQuery({
    queryKey: ["links"],
    queryFn: () => apiFetch<SurveyLink[]>("/survey-links"),
  });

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

        const link = await apiFetch<SurveyLink>("/survey-links", {
          method: "POST",
          body: JSON.stringify({
            template_id: template.id,
            link_type: "open",
          }),
        });

        return { template, link };
    },
    onSuccess: ({ link }) => {
      void queryClient.invalidateQueries({ queryKey: ["templates"] });
      void queryClient.invalidateQueries({ queryKey: ["links"] });
      setCreatedLink(link);
      reset();
    },
  });
  const createOpenLink = useMutation({
    mutationFn: (templateId: string) =>
      apiFetch<SurveyLink>("/survey-links", {
        method: "POST",
        body: JSON.stringify({
          template_id: templateId,
          link_type: "open",
        }),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["links"] });
    },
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

  const { fields, append, remove } = useFieldArray({
    control,
    name: "questions",
  });
  const watchedQuestions = watch("questions");

  const onSubmit = handleSubmit(async (values) => {
    await createTemplate.mutateAsync(values);
  });

  const canManage = user?.role === "admin";

  return (
    <div className="page two-column">
      <section className="panel">
        <div className="section-heading">
          <h2>Encuestas publicadas</h2>
          <p className="muted">
            Consulta tus encuestas y copia su link público cuando lo necesites.
          </p>
        </div>

        <div className="stack">
          {templatesQuery.data?.map((template) => (
            <article key={template.id} className="subpanel">
              {(() => {
                const openLink = linksQuery.data?.find(
                  (link) =>
                    link.template_id === template.id &&
                    link.link_type === "open",
                );

                return (
                  <>
                    <div className="template-header">
                      <div>
                        <strong>{template.name}</strong>
                        <p className="muted">
                          Versión {template.version} ·{" "}
                          {template.is_active ? "Activa" : "Inactiva"}
                        </p>
                      </div>
                      <span className="badge">
                        {template.questions.length} preguntas
                      </span>
                    </div>
                    <ul className="question-preview">
                      {template.questions.map((question) => (
                        <li key={question.id}>
                          {question.display_order}. {question.prompt}
                        </li>
                      ))}
                    </ul>
                    <div className="template-actions">
                      {!openLink ? (
                        <button
                          type="button"
                          className="ghost-button"
                          disabled={
                            !template.is_active || createOpenLink.isPending
                          }
                          onClick={() => createOpenLink.mutate(template.id)}
                        >
                          {createOpenLink.isPending
                            ? "Generando..."
                            : "Generar link público"}
                        </button>
                      ) : null}
                      {openLink ? (
                        <button
                          type="button"
                          className="primary-button"
                          onClick={() =>
                            navigator.clipboard.writeText(openLink.url)
                          }
                        >
                          Copiar enlace
                        </button>
                      ) : null}
                    </div>
                    {openLink ? (
                      <div className="link-box">
                        <p className="muted">
                          Link público disponible para esta encuesta
                        </p>
                        <a
                          href={openLink.url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-link"
                        >
                          {openLink.url}
                        </a>
                      </div>
                    ) : null}
                  </>
                );
              })()}
              {!template.is_active ? (
                <p className="muted">
                  Activa esta encuesta para publicar un link.
                </p>
              ) : null}
              {createOpenLink.error ? (
                <p className="field-error">{createOpenLink.error.message}</p>
              ) : null}
            </article>
          ))}
          {!templatesQuery.data?.length ? (
            <p>Aún no hay encuestas registradas.</p>
          ) : null}
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2>Nueva encuesta</h2>
          <p className="muted">
            Crea una encuesta y genera su link público en el mismo flujo.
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
                Usar versión sugerida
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
              La versión sugerida incluye una base lista para compartir de forma
              masiva.
            </p>
            {createdLink ? (
              <div className="link-box">
                <p className="muted">Link público generado</p>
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
                    onClick={() => navigator.clipboard.writeText(createdLink.url)}
                  >
                    Copiar link
                  </button>
                </div>
              </div>
            ) : null}
            <label>
              Nombre
              <input
                {...register("name")}
                placeholder="Encuesta después de la llamada"
              />
              {errors.name ? (
                <span className="field-error">{errors.name.message}</span>
              ) : null}
            </label>

            <label>
              Descripción
              <textarea
                {...register("description")}
                rows={3}
                placeholder="Qué quieres medir con esta encuesta"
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
                      <option value="single_choice">Opción única</option>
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
                        Min
                        <input
                          {...register(`questions.${index}.min_value`, {
                            valueAsNumber: true,
                          })}
                          type="number"
                        />
                      </label>
                      <label>
                        Máx.
                        <input
                          {...register(`questions.${index}.max_value`, {
                            valueAsNumber: true,
                          })}
                          type="number"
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
              <p className="field-error">
                {errors.questions.message as string}
              </p>
            ) : null}
            {createTemplate.error ? (
              <p className="field-error">{createTemplate.error.message}</p>
            ) : null}

            <button
              type="submit"
              className="primary-button"
              disabled={isSubmitting || createTemplate.isPending}
            >
              {createTemplate.isPending
                ? "Creando encuesta..."
                : "Crear encuesta y generar link"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
