# Notas para CRM futuro: identidad y calidad de respondentes

- Fecha: 2026-04-03
- Estado: Pendiente de implementacion
- Objetivo: conservar decisiones de diseno discutidas, sin confundirlas con comportamiento real ya implementado

## Importante

Este documento contiene criterios y propuestas para la futura fase CRM.

No debe asumirse que todo lo descrito aqui ya esta implementado.

## Ya implementado hoy

- La respuesta publica puede capturar `respondent_phone`.
- El telefono se guarda como dato estructurado en `survey_responses`.
- El telefono no se usa como llave foranea ni como identidad canonica de cliente.

## Criterios acordados

### 1. No contar respuestas de origen desconocido como verdad de negocio

- La analitica que impacte KPI, calidad o decisiones operativas no deberia mezclar respuestas verificadas con respuestas de origen incierto.
- El objetivo futuro es que los respondentes relevantes sean clientes conocidos o verificables.

### 2. El telefono no debe ser PK del cliente

- Un cliente puede tener varios telefonos.
- Un telefono puede cambiar de duenio o reciclarse.
- Un telefono no es una identidad suficientemente estable para ser clave primaria.

## Recomendacion de modelo futuro para CRM

### Entidades

- `customers.id` como PK tecnica
- `customer_phones.id` como PK tecnica
- `customer_phones.customer_id` como FK a `customers.id`
- `customer_phones.phone_normalized` como valor indexado

### Atributos sugeridos en telefonos

- `phone_raw`
- `phone_normalized`
- `is_primary`
- `is_whatsapp`
- `is_verified`
- `status`

## Reconciliacion futura entre respuestas y clientes

- Una respuesta puede capturarse primero sin `customer_id`.
- Despues, cuando exista CRM, se puede intentar reconciliar por telefono normalizado, email u otras senales.
- Si el match es confiable, la respuesta deberia poder asociarse a `customer_id`.
- La identidad canonica de negocio debe ser `customer_id`, no el telefono.

## Calidad y verificacion de respuestas

### Campos sugeridos

- `verification_status`
- `quality_flag`
- `respondent_phone_normalized`
- `matched_customer_id`

### Estados sugeridos

- `pending_verification`
- `verified`
- `rejected`

### Flags sugeridos

- `duplicate_suspected`
- `spam_suspected`
- `high_frequency_same_phone`
- `same_case_repeat`
- `manual_review_required`

## Analitica futura

### Vista oficial

- Debe usar por defecto solo respuestas verificadas y aptas para KPI.

### Vista exploratoria

- Puede incluir todas las respuestas, pero separando claramente verificadas, no verificadas y sospechosas.

## Heuristicas futuras para abuso o sesgo

No borrar automaticamente respuestas por frecuencia. Primero clasificar.

Senales sugeridas:

- mismo telefono + misma `interaction_reference` + corto intervalo -> probable duplicado
- mismo telefono + muchas respuestas en pocos minutos -> probable patron anomalo
- mismo telefono + referencias distintas + dias distintos -> puede ser comportamiento legitimo
- mismo telefono + varios casos reales -> no asumir fraude automaticamente

## Regla de negocio sugerida

- conservar el dataset crudo para auditoria
- separar el dataset oficial usado en analitica ejecutiva
- poder explicar por que una respuesta quedo fuera de KPI

## Posible evolucion a CRM ligero

Si el producto evoluciona, una ruta razonable no es saltar directo a un CRM completo, sino a un CRM ligero apoyado en la informacion ya capturada.

### Alcance sugerido para CRM ligero

- libreta de contactos
- historial de respuestas por contacto
- telefono y email normalizados
- notas internas
- etiquetas o segmentos simples
- trazabilidad por referencia o campana

### Beneficio esperado

- hacer util la data recolectada mas alla de una sola encuesta
- aumentar recurrencia del producto
- mejorar seguimiento comercial o de servicio

### Limite recomendado

No convertir esta fase en:

- pipeline comercial completo
- automatizacion profunda
- CRM generalista

La identidad del producto debe seguir siendo ligera y enfocada.

## Pendientes cuando inicie CRM

1. Definir politica de normalizacion de telefono
2. Crear entidad de telefonos por cliente
3. Disenar reconciliacion respuesta -> cliente
4. Introducir `verification_status`
5. Introducir `quality_flag`
6. Definir reglas de deduplicacion por telefono, referencia y ventana temporal
7. Ajustar dashboard para diferenciar metricas oficiales vs exploratorias
8. Definir alcance exacto de CRM ligero vs CRM completo
