# Tablas científicas

**`embrapa_48_modelos.csv`** Los 48 modelos brasileños, ejecutados por DeltaX sobre sus propias muestras.

- Tipo: cálculo. 48 filas.
- Período: Publicación de Embrapa, entrenada en Brasil.
- Fuente: Embrapa, doi 10.48432/4HRRJQ; DeltaX-CoffeeProbability.
- Calidad: Errores iguales a los declarados en los 48 modelos.
- Licencia: Métricas de DeltaX. Los modelos y muestras son CC BY-NC 4.0 y no se copian aquí.
- Actualización: No cambia.

**`embrapa_prueba_el_salvador.json`** Prueba de aplicabilidad en los 28 territorios: parecido con las muestras de Brasil, ritmo del año y muestras necesarias.

- Tipo: cálculo. 3 filas.
- Período: Un año de satélite.
- Fuente: modelos/embrapa_adaptacion.py.
- Calidad: Sin validación en El Salvador: no es un mapa de café.
- Licencia: Cálculo de DeltaX.
- Actualización: Al tener parcelas de campo.

**`embrapa_originales_en_deltax.csv`** Respuesta de los 12 modelos de bandas originales a las series de DeltaX.

- Tipo: cálculo. 3204 filas.
- Período: Un año de satélite.
- Fuente: modelos/embrapa_en_salvador.R.
- Calidad: Sin validación en El Salvador: no es un mapa de café.
- Licencia: Cálculo de DeltaX.
- Actualización: No cambia.

## Cómo se usan

`consumo/variables_cafe.py` arma las variables de entrenamiento de un modelo de café con sombra y la tabla de suelo que recibe `analysis.mjs`.

## Alcance territorial

Cada fila describe las parcelas candidatas que el maestro asigna al territorio, no la finca ni su límite legal. Los bosques y demás usos del suelo se registran aparte, en los círculos de la Tarea 7.

Cada tabla está una sola vez en GitHub. `metadatos.json` trae las unidades de cada columna. Ninguna es una medición certificada en terreno.

## Historial del aviso

Esta sección es histórica. No describe la situación actual de ninguna cooperativa.

- **Cambio:** el 1 de enero de 2027 se reemplazó el aviso y se retiró la clasificación «en revisión».
- **Motivo:** la distancia, la altitud y las parcelas compartidas ya están declaradas en el maestro y no demuestran un error.
- **Aviso anterior:** «Cada fila describe las parcelas que el maestro asigna al territorio, no un límite confirmado de la cooperativa. En los territorios en revisión hay señales de que esas parcelas no corresponden a su finca: no use sus filas como dato de la cooperativa.»
- **Cooperativas que tenían esa clasificación:** SV-02, SV-04, SV-05, SV-06, SV-07, SV-08, SV-10, SV-17, SV-18, SV-20, SV-21, SV-23, SV-25.
- **Registro completo:** `DeltaX-MRV, panama-dashboard-2027/consumo/alcance_territorial.json`, campo `rectificacion`.
