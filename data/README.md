# Contrato de datos reales

El motor central publica data/coffee.json (no generado todavía). Objeto con attribution, source, model y records. Cada registro incluye country (SV/PE/DO/PA), id (ID canónico), year, observed_ha, classified_ha, probability_mean, threshold, y opcionalmente density_per_ha, density_source (densidad validada). Valores ausentes: null, nunca cero artificial. El modelo es 2026a; conservar versión y procedencia. No incluir credenciales ni datos privados. El terminal no inicia descargas.
