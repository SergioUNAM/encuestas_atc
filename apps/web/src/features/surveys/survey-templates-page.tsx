import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useFieldArray, useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

import { apiFetch } from "../../api/client";
import type { SurveyTemplate } from "../../api/types";
import { useAuth } from "../auth/auth-context";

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

export function SurveyTemplatesPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();

  const templatesQuery = useQuery({
    queryKey: ["templates"],
    queryFn: () => apiFetch<SurveyTemplate[]>("/survey-templates"),
  });

  const createTemplate = useMutation({
    mutationFn: async (values: TemplateForm) =>
      apiFetch<SurveyTemplate>("/survey-templates", {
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
                ? question.optionsText
                    ?.split(",")
                    .map((option) => option.trim())
                    .filter(Boolean) ?? []
                : null,
            min_value: question.type === "text" ? null : question.min_value,
            max_value: question.type === "text" ? null : question.max_value,
          })),
        }),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["templates"] });
      reset();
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
          <h2>Plantillas</h2>
          <p className="muted">Configura encuestas reutilizables para los distintos flujos de ATC.</p>
        </div>

        <div className="stack">
          {templatesQuery.data?.map((template) => (
            <article key={template.id} className="subpanel">
              <div className="template-header">
                <div>
                  <strong>{template.name}</strong>
                  <p className="muted">
                    Version {template.version} · {template.is_active ? "Activa" : "Inactiva"}
                  </p>
                </div>
                <span className="badge">{template.questions.length} preguntas</span>
              </div>
              <ul className="question-preview">
                {template.questions.map((question) => (
                  <li key={question.id}>
                    {question.display_order}. {question.prompt}
                  </li>
                ))}
              </ul>
            </article>
          ))}
          {!templatesQuery.data?.length ? <p>No hay plantillas registradas.</p> : null}
        </div>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2>Nueva plantilla</h2>
          <p className="muted">Disponible solo para administradores.</p>
        </div>

        {!canManage ? (
          <p>Tu rol actual solo puede consultar plantillas existentes.</p>
        ) : (
          <form className="stack" onSubmit={onSubmit}>
            <label>
              Nombre
              <input {...register("name")} placeholder="Encuesta post llamada" />
              {errors.name ? <span className="field-error">{errors.name.message}</span> : null}
            </label>

            <label>
              Descripcion
              <textarea {...register("description")} rows={3} placeholder="Objetivo de la encuesta" />
            </label>

            {fields.map((field, index) => {
              const currentType = watchedQuestions?.[index]?.type;

              return (
                <article key={field.id} className="subpanel">
                  <div className="template-header">
                    <strong>Pregunta {index + 1}</strong>
                    {fields.length > 1 ? (
                      <button type="button" className="ghost-button" onClick={() => remove(index)}>
                        Quitar
                      </button>
                    ) : null}
                  </div>

                  <label>
                    Texto
                    <input {...register(`questions.${index}.prompt`)} />
                  </label>

                  <label>
                    Ayuda
                    <input {...register(`questions.${index}.helper_text`)} />
                  </label>

                  <label>
                    Tipo
                    <select {...register(`questions.${index}.type`)}>
                      <option value="scale">Escala</option>
                      <option value="single_choice">Opcion unica</option>
                      <option value="text">Texto</option>
                      <option value="nps">NPS</option>
                    </select>
                  </label>

                  {currentType === "single_choice" ? (
                    <label>
                      Opciones separadas por coma
                      <input {...register(`questions.${index}.optionsText`)} placeholder="Excelente, Buena, Regular" />
                    </label>
                  ) : null}

                  {currentType !== "text" ? (
                    <div className="inline-grid">
                      <label>
                        Min
                        <input
                          {...register(`questions.${index}.min_value`, { valueAsNumber: true })}
                          type="number"
                        />
                      </label>
                      <label>
                        Max
                        <input
                          {...register(`questions.${index}.max_value`, { valueAsNumber: true })}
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

            {errors.questions ? <p className="field-error">{errors.questions.message as string}</p> : null}
            {createTemplate.error ? <p className="field-error">{createTemplate.error.message}</p> : null}

            <button type="submit" className="primary-button" disabled={isSubmitting || createTemplate.isPending}>
              {createTemplate.isPending ? "Guardando..." : "Guardar plantilla"}
            </button>
          </form>
        )}
      </section>
    </div>
  );
}
