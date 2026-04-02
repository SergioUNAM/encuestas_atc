# Style Guide

## Copy

### 1. No exponer en UI los terminos usados en el prompt o en la implementacion

La interfaz debe usar lenguaje natural y orientado a la tarea del usuario, no etiquetas internas ni terminos tecnicos que solo existen para pedirle algo al sistema.

Regla:
- Si un termino del prompt no aporta contexto real al usuario, no debe aparecer en la UI.

Ejemplo:
- Si internamente se pide "crear link abierto", en la UI debe mostrarse solo "Generar link" o "Copiar link".
- "Abierto" sobra si el usuario no necesita esa distincion para completar la tarea.

Criterio:
- Preferir textos cortos, directos y entendibles a la primera lectura.
- Nombrar la accion principal, no la implementacion.
- Evitar adjetivos redundantes cuando el contexto ya explica el comportamiento.
