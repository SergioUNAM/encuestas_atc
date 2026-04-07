# Escenarios de rentabilidad y despliegue

- Fecha: 2026-04-03
- Estado: Borrador de evaluacion
- Relacionado con:
  - `docs/disertaciones_producto_2026-04-03.md`
  - `docs/comparacion_mercado_y_diferenciadores_2026-04-03.md`
- Objetivo: evaluar si el modelo de cobro por encuesta puede ser rentable y cuales son sus requerimientos minimos de despliegue

## Importante

Este documento mezcla:

- costos de infraestructura con referencia publica
- supuestos internos de operacion y venta
- escenarios hipoteticos de pricing

Los costos de infraestructura estan anclados a fuentes publicas. Los costos comerciales y de implementacion son supuestos de trabajo y deben refinarse con experiencia real de ventas.

## 1. Hipotesis de modelo

El modelo evaluado no es una licencia SaaS recurrente tradicional.

La hipotesis es:

- vender encuestas como implementaciones puntuales o semi puntuales
- cobrar por encuesta publicada o por paquete de implementacion
- ajustar el precio segun complejidad y personalizacion
- incluir dashboard base y acceso a la data

La razon de esta hipotesis es que parte del cliente objetivo puede requerir:

- una encuesta al ano
- campañas muy ocasionales
- una experiencia profesional sin querer pagar una licencia anual

## 2. Requerimientos minimos de despliegue

### 2.1 Superficies del producto que deben existir

#### Interfaz 1. Panel del cliente o administrador

Debe cubrir como minimo:

- autenticacion
- creacion de encuestas
- configuracion de preguntas
- publicacion por enlace
- consulta de respuestas
- analitica base
- acceso o exportacion de datos

#### Interfaz 2. Encuesta publica

Debe cubrir como minimo:

- carga publica de la encuesta por enlace
- experiencia mobile first
- captura de respuestas
- pantalla de confirmacion
- presentacion del aviso de privacidad cuando aplique

### 2.2 Componentes tecnicos minimos

Para soportar ambas superficies de manera productiva, el despliegue minimo recomendable es:

- frontend web para panel y encuesta publica
- API backend
- base de datos PostgreSQL
- reverse proxy con HTTPS
- backups
- monitoreo basico

### 2.3 Arquitectura minima recomendable

#### Opcion minima funcional

Un solo servidor con:

- frontend estatico servido por reverse proxy
- backend API
- PostgreSQL en la misma maquina

Esta opcion reduce costo y complejidad, pero tiene menor margen de maniobra en rendimiento y mantenimiento.

#### Opcion minima profesional recomendada

Un solo VPS bien dimensionado para:

- frontend del panel
- frontend de encuesta publica
- FastAPI
- PostgreSQL
- reverse proxy
- snapshots o backups programados

Para etapa inicial, no es obligatorio separar frontend, API y base de datos en nodos distintos.

## 3. Referencia publica de costos de infraestructura

### 3.1 AWS Lightsail

Referencia oficial:

- plan Linux de 2 GB RAM, 2 vCPU y 60 GB SSD: 12 USD/mes
- plan Linux de 4 GB RAM, 2 vCPU y 80 GB SSD: 24 USD/mes
- block storage: 0.10 USD por GB al mes
- snapshots: 0.05 USD por GB al mes
- load balancer: 18 USD/mes

Para esta evaluacion, el plan de 4 GB es la referencia recomendable. El de 2 GB podria funcionar como minimo tecnico, pero es mas fragil si API y PostgreSQL comparten host.

### 3.2 DigitalOcean

Referencia oficial:

- Droplets desde 4 USD/mes
- incluye monitoreo y firewalls
- incluye 500 GiB mensuales de transferencia de salida en cada Droplet

La referencia publica confirma que existe un piso bajo de costo para una implementacion inicial.

### 3.3 Hetzner Cloud

Referencia oficial:

- cloud servers compartidos desde 3.79 EUR o 4.59 USD al mes, segun region y tipo

Esto sirve como benchmark de piso de infraestructura low cost.

### 3.4 Tipo de cambio de referencia para calculos rapidos

Para convertir montos en USD a MXN, este documento usa solo como referencia un tipo de cambio cercano a 18.095 MXN por USD reportado por Banco de Mexico al 30 de marzo de 2026.

El tipo de cambio real puede variar, por lo que los montos en MXN deben tratarse como aproximaciones.

## 4. Despliegue minimo recomendado para vender en produccion

### Stack minimo

- 1 VPS Linux con 4 GB RAM
- 2 vCPU
- 80 GB SSD
- Docker o despliegue equivalente
- reverse proxy con TLS
- snapshots

### Costo mensual base de referencia

Tomando Lightsail como referencia base:

- VPS 4 GB: 24 USD/mes
- snapshot sobre 80 GB: 4 USD/mes

Subtotal tecnico base:

- 28 USD/mes
- aproximadamente 507 MXN/mes usando 18.095 MXN por USD

### Notas sobre este subtotal

- no incluye dominio
- no incluye servicio de correo transaccional
- no incluye CDN
- no incluye balanceador
- no incluye costo humano de operacion

Es un piso tecnico, no el costo total del negocio.

## 5. Costos internos supuestos para evaluar rentabilidad

Estos valores no provienen de una fuente externa. Son supuestos de trabajo para saber si el modelo tiene sentido.

### Supuesto de costo comercial

Costo interno de tiempo comercial y discovery:

- 300 MXN por hora

### Supuesto de costo operativo o implementacion

Costo interno de configuracion, QA, ajustes y entrega:

- 400 MXN por hora

### Supuesto de prorrateo de infraestructura

Para una operacion pequena, se puede cargar por encuesta una fraccion del costo mensual de infraestructura.

En este documento se usa como referencia:

- 300 MXN por encuesta basica
- 400 MXN por encuesta con branding
- 600 MXN por encuesta con analitica y soporte

No porque la infraestructura realmente cueste eso por unidad, sino para no subestimar soporte, almacenamiento, backups y operacion base.

## 6. Tres escenarios

## Escenario 1. Encuesta basica

### Alcance sugerido

- 1 encuesta
- panel de administracion estandar
- publicacion por enlace
- dashboard base
- acceso a respuestas y exportacion simple
- branding minimo o nulo

### Horas supuestas

- venta y discovery: 4 horas
- implementacion y QA: 6 horas

### Costo estimado

- comercial: 1,200 MXN
- implementacion: 2,400 MXN
- infraestructura prorrateada: 300 MXN

Costo total estimado:

- 3,900 MXN

### Precio sugerido

- 7,500 a 9,000 MXN por encuesta

### Margen bruto estimado

- a 7,500 MXN: 48%
- a 9,000 MXN: 57%

### Lectura

Este escenario puede funcionar si el producto es muy repetible y la venta no consume demasiadas horas.

Si cada venta requiere demasiado acompanamiento, el margen se erosiona rapido.

## Escenario 2. Encuesta con branding y personalizacion controlada

### Alcance sugerido

- 1 encuesta
- configuracion de imagen mas profesional
- branding del cliente
- ajustes visuales controlados
- dashboard base
- exportacion simple

### Horas supuestas

- venta y discovery: 6 horas
- implementacion y QA: 12 horas

### Costo estimado

- comercial: 1,800 MXN
- implementacion: 4,800 MXN
- infraestructura prorrateada: 400 MXN

Costo total estimado:

- 7,000 MXN

### Precio sugerido

- 14,000 a 18,000 MXN por encuesta

### Margen bruto estimado

- a 14,000 MXN: 50%
- a 18,000 MXN: 61%

### Lectura

Este parece el escenario mas sano para el caso de "quiero algo profesional y no quiero pagar licencia anual".

El cliente percibe valor visible y el ticket ya soporta mejor la venta activa.

## Escenario 3. Encuesta con analitica, acompanamiento y soporte

### Alcance sugerido

- 1 encuesta
- branding controlado
- dashboard base
- lectura inicial de resultados
- soporte de puesta en marcha
- exportacion y entrega mas cuidada
- acompanamiento breve posterior al levantamiento

### Horas supuestas

- venta y discovery: 8 horas
- implementacion y QA: 16 horas
- lectura y entrega de resultados: 6 horas

### Costo estimado

- comercial: 2,400 MXN
- implementacion y QA: 6,400 MXN
- analisis y entrega: 2,400 MXN
- infraestructura prorrateada: 600 MXN

Costo total estimado:

- 11,800 MXN

### Precio sugerido

- 24,000 a 32,000 MXN por encuesta

### Margen bruto estimado

- a 24,000 MXN: 51%
- a 32,000 MXN: 63%

### Lectura

Este escenario tiene mejor margen absoluto, pero tambien mas riesgo de convertirse en servicio manual.

Solo conviene si la parte analitica y de acompanamiento tiene plantillas y un proceso repetible.

## Escenario 4. Encuesta a la medida con logica y acciones especificas

### Cuando aplica

Este escenario existe para casos donde las plantillas, configuraciones y paquetes base ya no alcanzan.

Ejemplos:

- encuesta con logica de negocio compleja
- ramificaciones no estandar
- validaciones especiales
- acciones disparadas por respuestas concretas
- integraciones
- reportes o tableros fuera del estandar
- requerimientos fuertes de branding o experiencia

### Lectura comercial

En este caso ya no conviene vender un paquete fijo.

La salida correcta es:

- contacto con ventas
- levantamiento de requerimientos
- estimacion de alcance
- cotizacion especifica

### Por que no debe meterse a fuerza en los paquetes base

Si un caso de este tipo se vende como si fuera una encuesta estandar:

- se destruye el margen
- se alarga la implementacion
- se dispara el soporte
- se contamina el roadmap con excepciones de cliente

### Criterios para mandarlo a ventas

Se recomienda clasificar como "contactar con ventas" cuando aparezca cualquiera de estos puntos:

- mas de un flujo complejo de ramificacion
- reglas especiales de validacion
- disparo de acciones externas o internas por respuesta
- branding o UX fuera del set parametrizable
- entrega analitica no cubierta por el dashboard base
- integraciones con sistemas del cliente
- requerimientos de cumplimiento o seguridad por encima del estandar

### Implicacion de pricing

Aqui el precio ya no deberia basarse solo en "una encuesta".

Deberia construirse con base en:

- complejidad funcional
- esfuerzo de discovery
- horas de implementacion
- QA
- soporte
- riesgo tecnico

### Forma recomendada de presentarlo

Los paquetes publicos pueden mantenerse simples:

- Basica
- Branding
- Analitica y soporte

Y agregar una cuarta salida comercial:

- A la medida -> contactar con ventas

Eso protege el modelo y evita que la promesa publica se vuelva confusa.

## 7. Tabla resumen

| Escenario | Precio sugerido | Costo estimado | Margen bruto aprox. | Comentario |
|---|---:|---:|---:|---|
| Basica | 7,500 a 9,000 MXN | 3,900 MXN | 48% a 57% | Viable solo con mucha repetibilidad |
| Branding | 14,000 a 18,000 MXN | 7,000 MXN | 50% a 61% | Mejor equilibrio entre valor y esfuerzo |
| Analitica y soporte | 24,000 a 32,000 MXN | 11,800 MXN | 51% a 63% | Mejor ticket, pero riesgo de operacion manual |
| A la medida | Cotizacion por ventas | Variable | Variable | Solo para casos fuera del producto parametrizable |

## 8. Conclusiones de rentabilidad

### Si puede ser rentable si

- el ticket promedio no cae demasiado
- la implementacion se vuelve parametrizable
- la venta activa logra cerrar oportunidades sin excesivo tiempo comercial
- el producto evita personalizacion artesanal en cada encuesta

### Se vuelve dificil si

- se cobra como proyecto barato
- cada cliente pide ajustes unicos
- el proceso comercial consume demasiadas horas
- el producto depende de acompañamiento intensivo para operar

## 9. Lectura honesta del modelo

Este modelo no parece ideal para un SaaS puro de autoservicio desde el inicio.

Se parece mas a:

- software productizado
- con venta consultiva ligera
- y alcance empaquetado por encuesta

La rentabilidad no depende tanto del costo del VPS, porque ese costo base es relativamente bajo.

Depende mucho mas de:

- costo de adquisicion
- horas de discovery
- horas de implementacion
- grado de personalizacion

### Carga real del primer ano si todo recae en una sola persona

Si durante el primer ano una sola persona absorbe:

- desarrollo
- despliegue
- soporte
- infraestructura
- mejoras de producto
- busqueda activa de clientes
- prospeccion presencial o en linea

entonces el cuello de botella principal no es el VPS, sino la capacidad humana disponible.

En esa etapa, el negocio carga sobre:

- tiempo de construir
- tiempo de operar
- tiempo de vender

Eso implica que incluso un producto prometedor puede frenarse si cada frente compite por las mismas horas de trabajo.

### Lectura especifica para adquisicion presencial o en linea

La busqueda activa de clientes, ya sea:

- presencial
- por referidos
- por outreach digital
- por demostraciones en linea

introduce un costo real aunque no se pague una nomina externa.

Ese costo existe como:

- tiempo no invertido en producto
- tiempo no invertido en soporte
- tiempo no invertido en roadmap

Por eso, aunque en el papel el primer ano parezca "barato" por no pagar sueldos externos, el costo de oportunidad sigue siendo alto.

## 10. Recomendacion

Si se quiere probar este modelo, la mejor forma no es arrancar con un solo precio.

Conviene ofrecer tres paquetes con limites claros:

1. basico
2. branding
3. branding + analitica y soporte
4. a la medida bajo contacto comercial

Y medir:

- tiempo real para cerrar
- tiempo real para implementar
- costo real de soporte
- tasa de recompra o referidos

## 11. Siguiente validacion recomendada

Antes de comprometerse con este modelo, conviene hacer una prueba comercial con 5 a 10 clientes potenciales y responder:

1. Cuanto estan dispuestos a pagar por una implementacion puntual?
2. Que tan importante es el branding profesional?
3. Les hace mas sentido pagar por encuesta, por campaña o por bolsa de respuestas?
4. Que extras si estarian dispuestos a pagar: branding, analitica, exportacion, soporte?
5. En que casos esperarían una solucion a la medida en lugar de un paquete cerrado?

## 12. Fuentes externas usadas

- AWS Lightsail pricing: https://aws.amazon.com/lightsail/pricing/
- DigitalOcean Droplets: https://www.digitalocean.com/products/droplets
- Hetzner Cloud: https://www.hetzner.com/cloud/
- Banco de Mexico, referencia cambiaria: https://www.banxico.org.mx/SieInternet/consultarDirectorioInternetAction.do?accion=consultarCuadroAnalitico&idCuadro=CA18&locale=es&sector=-1
- INEGI, mipymes e internet: https://inegi.org.mx/contenidos/saladeprensa/aproposito/2025/EAP_MIPYMES_25.pdf
- IFT / ENDUTIH: https://www.ift.org.mx/comunicacion-y-medios/comunicados-ift/es/encuesta-nacional-sobre-disponibilidad-y-uso-de-tecnologias-de-la-informacion-en-los-hogares-endutih-1
- Typeform pricing: https://www.typeform.com/pricing
- QuestionPro pricing: https://www.questionpro.com/pricing/
- QuestionPro minimum subscription: https://www.questionpro.com/help/pricing.html

## 13. Escenario SaaS puro de autoservicio

### Hipotesis

La plataforma cambia de paradigma:

- sin implementacion manual por cliente
- sin venta consultiva como parte normal del flujo
- compra directa
- uso autoservicio
- precio publico de 250 MXN por encuesta

Este escenario solo tiene sentido si la experiencia de creacion, publicacion y resultados es lo bastante buena para que el cliente no dependa de acompanamiento operativo.

### Reglas de interpretacion del precio

Para este calculo se asume:

- 250 MXN por encuesta publicada o activada
- el cliente usa el panel por autoservicio
- el costo de cobro incluye pasarela de pago

### Costo variable por transaccion

Tomando Stripe Mexico como referencia oficial:

- 3.6% + 3 MXN por tarjeta nacional exitosa
- IVA aplicable sobre las comisiones para negocios en Mexico

Sobre un precio de 250 MXN:

- comision base de Stripe: 12.00 MXN
- IVA sobre comision: 1.92 MXN
- costo total de cobro: 13.92 MXN

Ingreso neto por encuesta despues de cobro:

- 236.08 MXN

### Costos fijos mensuales de referencia

#### Piso tecnico

- VPS 4 GB + snapshot: 507 MXN/mes aprox.
- dominio prorrateado: 25 MXN/mes aprox.

Total fijo de piso:

- 532 MXN/mes aprox.

#### SaaS minimo operable

Ademas del piso tecnico, se agrega una reserva operativa para:

- correo transaccional
- monitoreo
- margen de backups y servicios menores

Reserva operativa sugerida:

- 368 MXN/mes

Total fijo de referencia:

- 900 MXN/mes aprox.

#### SaaS mas serio

Con un poco mas de holgura para:

- correo
- observabilidad
- incidentes menores
- almacenamiento y crecimiento moderado

Total fijo de referencia:

- 1,500 MXN/mes aprox.

### Masa critica para pagar solo alojamiento y servicios

Formula:

- encuestas necesarias por mes = costo fijo mensual / ingreso neto por encuesta

#### Escenario piso tecnico

- 532 / 236.08 = 2.25

Masa critica:

- 3 encuestas al mes

#### Escenario SaaS minimo operable

- 900 / 236.08 = 3.81

Masa critica:

- 4 encuestas al mes

#### Escenario SaaS mas serio

- 1,500 / 236.08 = 6.35

Masa critica:

- 7 encuestas al mes

### Lectura correcta del resultado

La masa critica para pagar solo infraestructura es baja.

Eso significa que:

- el alojamiento no es el problema principal
- el cuello de botella real no esta en el VPS

El problema real aparece cuando se agrega:

- adquisicion de clientes
- soporte
- producto
- desarrollo
- administracion

### Masa critica con gasto operativo adicional

Si ademas del alojamiento se agrega gasto mensual de operacion, el panorama cambia rapido.

#### Si el gasto operativo extra es 5,000 MXN/mes

- costo total mensual usando SaaS minimo operable: 5,900 MXN
- 5,900 / 236.08 = 24.99

Masa critica:

- 25 encuestas al mes

#### Si el gasto operativo extra es 15,000 MXN/mes

- costo total mensual usando SaaS minimo operable: 15,900 MXN
- 15,900 / 236.08 = 67.35

Masa critica:

- 68 encuestas al mes

#### Si el gasto operativo extra es 30,000 MXN/mes

- costo total mensual usando SaaS minimo operable: 30,900 MXN
- 30,900 / 236.08 = 130.89

Masa critica:

- 131 encuestas al mes

### Conclusion del escenario autoservicio

Si el analisis se limita a pagar alojamiento y servicios, el modelo parece muy sano porque con 3 a 7 encuestas al mes ya cubres base tecnica.

Pero si el negocio requiere:

- busqueda activa de clientes
- soporte
- evolucion de producto
- operacion continua

entonces la masa critica real sube mucho.

### Opinion preliminar

Un SaaS puro a 250 MXN por encuesta puede sostener infraestructura sin problema.

La pregunta dificil no es si paga el servidor.

La pregunta real es si puede sostener:

- adquisicion
- soporte
- producto
- crecimiento

Sin un canal organico fuerte o una conversion muy buena, el riesgo es que 250 MXN sea atractivo para el cliente pero demasiado poco para sostener una maquina comercial activa.

Ese riesgo aumenta si competidores especializados ya capturan la demanda organica de categoria.

Si una plataforma como `encuesta.com` aparece primero o muy arriba cuando el usuario busca "encuestas", entonces el modelo a 250 MXN depende menos de solo tener buen precio y mas de:

- construir distribucion propia
- convertir mejor que el competidor
- o absorber mayor costo de adquisicion

### Condicion para que el modelo tenga sentido

Este precio puede funcionar si al menos una de estas condiciones se cumple:

- la adquisicion es barata
- hay canal de referidos o alianzas
- el soporte por cliente es casi nulo
- la operacion es altamente automatizada
- el cliente compra varias encuestas y no solo una

## 14. Puede aumentar el precio?

### Respuesta corta

Si, hay margen para subirlo.

### Por que

Las referencias oficiales de mercado muestran precios bastante mayores en plataformas conocidas:

- Typeform Basic: 29 USD/mes
- Typeform Plus: 59 USD/mes
- Typeform Business: 99 USD/mes
- SurveyMonkey Flex: 49 USD/mes
- SurveyMonkey Standard: 99 USD/mes
- QuestionPro Essentials: 35 USD/mes facturados anualmente
- QuestionPro Advanced: 99 USD/mes facturados anualmente

Con un tipo de cambio cercano a 18.095 MXN por USD, esas referencias equivalen aproximadamente a:

- 29 USD -> 525 MXN
- 35 USD -> 633 MXN
- 49 USD -> 887 MXN
- 59 USD -> 1,068 MXN
- 99 USD -> 1,791 MXN

### Lectura correcta

No es una comparacion uno a uno, porque esas referencias son suscripciones y aqui se esta evaluando un cobro por encuesta.

Pero si sirven para mostrar algo importante:

- 250 MXN esta muy por debajo del rango visible de plataformas especializadas
- existe espacio para explorar un precio mayor sin salirte del territorio de "opcion accesible"

### Conclusion preliminar

Un precio de 250 MXN puede ser atractivo para adopcion, pero probablemente deja poco espacio si el modelo requiere:

- adquisicion paga
- soporte
- operacion comercial activa

Si el producto entrega:

- imagen profesional
- dashboard
- data
- mejor experiencia que una opcion gratuita

entonces precios como 350 MXN, 500 MXN o incluso mas pueden seguir siendo razonables dependiendo del alcance.

## 15. Escenario autoservicio con un agente de ventas adicional

### Supuesto base

Se mantiene:

- operacion del primer ano resuelta personalmente por el fundador
- desarrollo, despliegue y soporte base cubiertos personalmente

Y se agrega:

- 1 agente de ventas adicional

### Supuestos del agente comercial

Estos valores son supuestos de trabajo, no datos contractuales cerrados.

- fijo mensual: 18,000 MXN
- comision por encuesta cerrada: 8% del precio de venta

### Efecto de la comision segun precio

#### Si el precio es 250 MXN

- ingreso bruto: 250 MXN
- Stripe estimado: 13.92 MXN
- comision de ventas: 20.00 MXN
- ingreso neto por encuesta antes de otros costos: 216.08 MXN

#### Si el precio es 350 MXN

- Stripe estimado: 17.52 MXN
- comision de ventas: 28.00 MXN
- ingreso neto: 304.48 MXN

#### Si el precio es 500 MXN

- Stripe estimado: 24.60 MXN
- comision de ventas: 40.00 MXN
- ingreso neto: 435.40 MXN

### Masa critica mensual para pagar infraestructura y el agente comercial

Para este calculo se toma como base el escenario SaaS minimo operable:

- infraestructura y servicios: 900 MXN/mes
- agente comercial fijo: 18,000 MXN/mes

Costo fijo mensual total:

- 18,900 MXN/mes

#### A 250 MXN por encuesta

- 18,900 / 216.08 = 87.47

Masa critica:

- 88 encuestas al mes

#### A 350 MXN por encuesta

- 18,900 / 304.48 = 62.07

Masa critica:

- 63 encuestas al mes

#### A 500 MXN por encuesta

- 18,900 / 435.40 = 43.40

Masa critica:

- 44 encuestas al mes

### Lectura fuerte

Con un agente comercial adicional, el precio de 250 MXN se vuelve mucho mas exigente.

No porque no pague la infraestructura, sino porque:

- el costo fijo comercial aparece de inmediato
- la comision tambien recorta ingreso unitario

### Interpretacion practica

Si el canal depende de una persona dedicada a ventas, 250 MXN por encuesta solo se ve sano si:

- el cierre es alto
- el ciclo de venta es corto
- el volumen mensual es real
- el soporte posterior sigue siendo muy bajo

Si cualquiera de esos puntos falla, el precio queda apretado.

### Opinion preliminar

Con un agente comercial adicional:

- 250 MXN parece buen precio de entrada, pero debil para escalar ventas activas
- 350 MXN empieza a verse mas defendible
- 500 MXN se ve mucho mas sano si el producto realmente entrega valor profesional

## 16. Conclusiones actualizadas

### Si el producto es autoservicio puro y organico

250 MXN puede funcionar como precio inicial.

Eso asume que la adquisicion organica no esta bloqueada por competidores mejor posicionados en buscadores.

### Si el producto requiere ventas activas

250 MXN puede quedarse corto demasiado rapido.

### Si se busca crecer con una maquina comercial minima

Conviene explorar al menos:

- 350 MXN como precio base
- 500 MXN como precio mas sostenible si el valor percibido es alto

### Recomendacion

No fijar 250 MXN como verdad definitiva todavia.

Conviene tratarlo como un punto de prueba y comparar al menos tres opciones:

- 250 MXN
- 350 MXN
- 500 MXN

Midiendo:

- conversion
- soporte
- recompra
- margen real

## 17. Ventaja estructural del autoservicio: internacionalizacion

Una plataforma de autoservicio tiene una ventaja importante frente a un modelo puramente consultivo:

- puede internacionalizarse mucho antes

### Por que

Si el flujo de compra, creacion, publicacion y analitica funciona sin acompanamiento intensivo, entonces el producto deja de depender tanto de:

- ventas locales uno a uno
- implementacion manual por cliente
- operacion comercial geografica

Eso abre la posibilidad de vender en mas mercados con la misma base de producto.

### Lo que vuelve atractivo este punto

- el software no esta amarrado a una sola ciudad o region
- el costo marginal por cliente nuevo es menor
- el mismo panel puede servir a clientes en distintos paises
- la encuesta publica puede responderse desde cualquier mercado

### Lo que si exige para ser real

La internacionalizacion no aparece sola por ser SaaS.

Requiere al menos:

- interfaz multimoneda o pricing claro por region
- soporte minimo en mas de un idioma si se quiere salir de mercado hispano
- pasarela de pago adecuada para cobros internacionales
- terminos y politicas compatibles con operacion transfronteriza
- capacidad de correo, dominio y entrega sin friccion

### Lectura estrategica

Este punto fortalece mucho mas el paradigma SaaS que el paradigma de implementacion puntual.

Porque en un modelo por proyecto:

- cada cliente adicional puede requerir mas tiempo humano
- el crecimiento internacional sigue cargando mucha friccion comercial

Mientras que en autoservicio:

- el crecimiento potencial no depende en la misma proporcion del equipo

### Implicacion sobre precio

Si el producto logra ser realmente autoservicio y distribuible, un precio aparentemente bajo como 250 MXN puede tener mas sentido como estrategia de adopcion.

Pero esa tesis solo funciona si:

- la adquisicion digital es eficiente
- no dependes de competir ciegamente contra actores ya posicionados como `encuesta.com` en terminos de descubrimiento
- el soporte sigue siendo bajo
- el producto es suficientemente claro para que el cliente opere solo

### Conclusion

La posibilidad de internacionalizarse es uno de los argumentos mas fuertes a favor del modelo SaaS puro.

No garantiza rentabilidad por si sola, pero si cambia la escala potencial del negocio.

## 18. Implicacion de CRM ligero sobre rentabilidad

Agregar un CRM ligero puede mejorar la economia del producto si logra una sola cosa:

- aumentar recurrencia y retencion

### Por que puede ayudar

Si el producto se queda solo en encuestas puntuales, muchos clientes compraran poco.

Si ademas ofrece:

- historial de contactos
- seguimiento basico
- vista consolidada de respuestas

entonces la plataforma puede volverse util entre una encuesta y otra.

Eso ayuda a:

- sostener uso recurrente
- justificar precio mayor
- mejorar retencion

### Riesgo

Si el CRM ligero crece mal definido, tambien puede:

- elevar mucho el costo de desarrollo
- elevar el costo de soporte
- frenar el foco del producto

### Recomendacion

Si se explora CRM ligero, debe hacerse como extension del nucleo existente:

- contactos
- historial
- segmentacion simple
- seguimiento ligero

No como segundo producto completo.
