import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

import { apiFetch } from "../../api/client";
import type { Customer, SurveyLink, SurveyTemplate } from "../../api/types";

const customerSchema = z.object({
  full_name: z.string().min(3, "Nombre requerido"),
  email: z.string().email("Correo invalido").optional().or(z.literal("")),
  phone: z.string().optional(),
  external_ref: z.string().optional(),
});

const linkSchema = z.object({
  link_type: z.enum(["unique", "open"]),
  customer_id: z.string().optional(),
  template_id: z.string().min(1, "Selecciona una plantilla"),
  interaction_reference: z.string().optional(),
  expires_at: z.string().optional(),
}).superRefine((values, ctx) => {
  if (values.link_type === "unique" && !values.customer_id) {
    ctx.addIssue({
      code: z.ZodIssueCode.custom,
      path: ["customer_id"],
      message: "Selecciona un cliente",
    });
  }
});

type CustomerForm = z.infer<typeof customerSchema>;
type LinkForm = z.infer<typeof linkSchema>;

export function SurveyLinksPage() {
  const queryClient = useQueryClient();

  const customersQuery = useQuery({
    queryKey: ["customers"],
    queryFn: () => apiFetch<Customer[]>("/customers"),
  });
  const templatesQuery = useQuery({
    queryKey: ["templates"],
    queryFn: () => apiFetch<SurveyTemplate[]>("/survey-templates"),
  });
  const linksQuery = useQuery({
    queryKey: ["links"],
    queryFn: () => apiFetch<SurveyLink[]>("/survey-links"),
  });

  const createCustomer = useMutation({
    mutationFn: (values: CustomerForm) =>
      apiFetch<Customer>("/customers", {
        method: "POST",
        body: JSON.stringify({
          ...values,
          email: values.email || null,
          phone: values.phone || null,
          external_ref: values.external_ref || null,
        }),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["customers"] });
      customerForm.reset();
    },
  });

  const createLink = useMutation({
    mutationFn: (values: LinkForm) =>
      apiFetch<SurveyLink>("/survey-links", {
        method: "POST",
        body: JSON.stringify({
          ...values,
          customer_id: values.link_type === "unique" ? values.customer_id : null,
          interaction_reference: values.interaction_reference || null,
          expires_at: values.expires_at || null,
        }),
      }),
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["links"] });
      linkForm.reset({
        link_type: "unique",
        customer_id: "",
        template_id: "",
        interaction_reference: "",
        expires_at: "",
      });
    },
  });

  const customerForm = useForm<CustomerForm>({
    resolver: zodResolver(customerSchema),
    defaultValues: {
      full_name: "",
      email: "",
      phone: "",
      external_ref: "",
    },
  });

  const linkForm = useForm<LinkForm>({
    resolver: zodResolver(linkSchema),
    defaultValues: {
      link_type: "unique",
      customer_id: "",
      template_id: "",
      interaction_reference: "",
      expires_at: "",
    },
  });
  const linkType = linkForm.watch("link_type");

  return (
    <div className="page two-column">
      <section className="panel stack">
        <div className="section-heading">
          <h2>Crear enlaces</h2>
          <p className="muted">Crea clientes, elige una versión y comparte el enlace.</p>
        </div>

        <form className="stack" onSubmit={customerForm.handleSubmit(async (values) => createCustomer.mutateAsync(values))}>
          <h3>Nuevo cliente</h3>
          <label>
            Nombre completo
            <input {...customerForm.register("full_name")} placeholder="María Pérez" />
          </label>
          <div className="inline-grid">
            <label>
              Email
              <input {...customerForm.register("email")} placeholder="cliente@correo.com" />
            </label>
            <label>
              Teléfono
              <input {...customerForm.register("phone")} placeholder="+52 555..." />
            </label>
          </div>
          <label>
            Referencia externa
            <input {...customerForm.register("external_ref")} placeholder="CRM-1004" />
          </label>
          {createCustomer.error ? <p className="field-error">{createCustomer.error.message}</p> : null}
          <button type="submit" className="ghost-button" disabled={createCustomer.isPending}>
            {createCustomer.isPending ? "Guardando..." : "Crear cliente"}
          </button>
        </form>

        <form className="stack" onSubmit={linkForm.handleSubmit(async (values) => createLink.mutateAsync(values))}>
          <h3>Nuevo enlace</h3>
          <label>
            Tipo de enlace
            <select {...linkForm.register("link_type")}>
              <option value="unique">Un enlace por cliente</option>
              <option value="open">Un enlace reutilizable</option>
            </select>
          </label>
          <p className="muted">
            {linkType === "open"
              ? "Puedes compartir el mismo enlace varias veces. No requiere un cliente previo."
              : "Cada enlace queda asociado a un cliente y se cierra al recibir una respuesta."}
          </p>
          {linkType === "unique" ? (
            <label>
              Cliente
              <select {...linkForm.register("customer_id")}>
                <option value="">Selecciona</option>
                {customersQuery.data?.map((customer) => (
                  <option key={customer.id} value={customer.id}>
                    {customer.full_name}
                  </option>
                ))}
              </select>
            </label>
          ) : null}
          <label>
            Versión
            <select {...linkForm.register("template_id")}>
              <option value="">Selecciona</option>
              {templatesQuery.data?.map((template) => (
                <option key={template.id} value={template.id}>
                  {template.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Referencia
            <input
              {...linkForm.register("interaction_reference")}
              placeholder={linkType === "open" ? "CSAT-Q2-2026" : "Llamada-78453"}
            />
          </label>
          <label>
            Fecha de cierre
            <input {...linkForm.register("expires_at")} type="datetime-local" />
          </label>
          {linkForm.formState.errors.customer_id ? (
            <p className="field-error">{linkForm.formState.errors.customer_id.message}</p>
          ) : null}
          {createLink.error ? <p className="field-error">{createLink.error.message}</p> : null}
          <button type="submit" className="primary-button" disabled={createLink.isPending}>
            {createLink.isPending ? "Generando..." : "Generar enlace"}
          </button>
        </form>
      </section>

      <section className="panel">
        <div className="section-heading">
          <h2>Enlaces recientes</h2>
          <p className="muted">Consulta los enlaces creados y vuelve a copiarlos cuando lo necesites.</p>
        </div>

        <div className="stack">
          {linksQuery.data?.map((link) => (
            <article key={link.id} className="subpanel">
              <div className="template-header">
                <div>
                  <strong>
                    {link.interaction_reference || (link.link_type === "open" ? "Enlace reutilizable" : "Sin referencia")}
                  </strong>
                  <p className="muted">
                    {new Date(link.created_at).toLocaleString("es-MX")} · {link.link_type === "open" ? "Reutilizable" : "Único"} ·{" "}
                    {link.status}
                  </p>
                </div>
                <button type="button" className="ghost-button" onClick={() => navigator.clipboard.writeText(link.url)}>
                  Copiar
                </button>
              </div>
              <a href={link.url} target="_blank" rel="noreferrer" className="inline-link">
                {link.url}
              </a>
            </article>
          ))}
          {!linksQuery.data?.length ? <p>Aún no hay enlaces creados.</p> : null}
        </div>
      </section>
    </div>
  );
}
