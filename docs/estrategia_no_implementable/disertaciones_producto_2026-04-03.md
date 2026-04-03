# Disertaciones de producto

- Fecha: 2026-04-03
- Estado: Abierto para evaluacion
- Objetivo: registrar discusiones de posicionamiento, modelo comercial y riesgos de producto sin confundirlas con alcance ya implementado

## Importante

Este documento contiene hipotesis y discusiones de producto.

No debe asumirse que todo lo descrito aqui ya esta decidido o implementado.

## Discusion 1. Posicionamiento como plataforma de encuestas accesible con analitica incluida

### Hipotesis

La plataforma podria enfocarse de forma total en brindar el servicio de creacion, publicacion y analitica de encuestas.

El posicionamiento deseado seria:

- por encima de Google Forms en control, presentacion y analitica
- por debajo de plataformas enterprise de costo alto
- con una propuesta simple de contratacion y uso

### Propuesta de valor base

- creacion de encuestas
- publicacion por enlace publico
- recoleccion de respuestas
- dashboard con analitica basica incluida
- acceso a la data recolectada
- experiencia mas profesional que una herramienta gratuita, sin complejidad enterprise

### Modelo comercial a evaluar

- cobro por encuesta
- paquete base con dashboard, analitica basica y acceso a datos

### Observacion critica sobre pricing

El termino "cobro por encuesta" necesita definicion estricta antes de convertirse en producto:

- por encuesta creada
- por encuesta publicada
- por encuesta activa
- por periodo de recoleccion
- por volumen de respuestas

Si esta unidad no se define bien, el modelo puede generar friccion comercial y confusion operativa.

### Ventajas de esta direccion

- enfoque de producto mas claro
- narrativa comercial mas facil de explicar
- menor dispersion funcional
- mayor probabilidad de construir una UX consistente
- posibilidad de competir por simplicidad y claridad, no por feature sprawl

### Riesgos o limites

- competir solo por precio puede empujar rapido a comoditizacion
- "un nivel arriba de Google Forms" exige una diferencia visible desde el primer uso
- si la analitica es demasiado basica, el diferencial puede quedarse corto
- si el pricing por encuesta no escala bien, puede castigar a clientes con uso recurrente

### Implicaciones de cumplimiento y privacidad

Si la plataforma permite recolectar datos personales, el producto no deberia descansar solo en una clausula generica. La responsabilidad del cliente puede y debe quedar clara, pero la plataforma tambien necesita controles propios.

#### Principios sugeridos

- obligar al cliente a declarar si la encuesta recolecta datos personales
- obligar al cliente a confirmar que cuenta con base legal para el tratamiento
- obligar al cliente a proveer su propio aviso de privacidad o el enlace al mismo
- mostrar al respondente el aviso del cliente, ademas del aviso de privacidad de la plataforma
- registrar evidencia de esta configuracion al momento de publicar la encuesta

#### Blindaje minimo recomendable

- checkbox o aceptacion explicita del cliente al publicar
- campo obligatorio para URL o texto del aviso de privacidad del cliente cuando aplique
- terminos de servicio y DPA alineados al modelo
- posibilidad de exportar y eliminar datos
- politica clara sobre datos sensibles o prohibidos

### Opinion preliminar

La direccion es razonable y tiene mas foco que intentar mezclar encuesta, CRM y operacion desde el inicio.

La parte correcta de la tesis no es solo "ser mas barato", sino ser:

- mas claro que una suite enterprise
- mas util que una herramienta gratuita
- suficientemente profesional para justificar pago

El riesgo principal no esta en el dashboard, sino en dos ambiguedades:

- una propuesta de valor que no muestre una diferencia real frente a Google Forms
- un esquema de cobro por encuesta que no deje claro que se paga y cuando

### Condiciones para que esta apuesta tenga sentido

- definir una unidad comercial exacta
- definir el diferencial minimo frente a herramientas gratuitas
- acotar bien la analitica incluida en el paquete base
- introducir desde el principio un flujo serio de privacidad y responsabilidad del cliente
- evitar prometer capacidades de compliance que el producto todavia no respalda

### Preguntas abiertas

1. El cobro sera por encuesta publicada, por campana o por periodo?
2. El acceso a la data sera exportacion simple o tambien API?
3. El dashboard basico incluira tendencias, comparativas y segmentacion o solo resumen general?
4. La plataforma permitira datos sensibles o los prohibira de entrada?
5. Habra limites por respuestas, almacenamiento o retencion?
