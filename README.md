# DeltaX – Coffee Probability

Terminal independiente para detectar superficies de café, consultar su evolución anual y estimar población únicamente con densidad de plantación validada.

## Fuente y alcance
- Forest Data Partnership, modelo 2026a, banda probability (0–1), 10 m, 2018–2024.
- Atribución: Produced by Google for the Forest Data Partnership. CC BY 4.0.
- https://developers.google.com/earth-engine/datasets/catalog/projects_forestdatapartnership_assets_coffee_model_2026a
- El Salvador (SV-01 a SV-25), Perú, República Dominicana y Panamá. Geometrías del maestro canónico, solo lectura.
- Los datos satelitales se obtienen exclusivamente por DeltaX-EarthEngine/MRV; esta aplicación no descarga del satélite ni ejecuta consultas automáticamente.

## Componentes
- index.html: terminal web bilingüe, consumo local de resultados reales.
- coffee_engine.py: función de análisis Earth Engine para integrar en el motor central cuando se autorice; no autentica, descarga ni ejecuta por sí sola.
- data/README.md: contrato de publicación de resultados.
- El código anterior de Soil se conserva en la rama legacy-soil-20261216. Soil está integrado en DeltaX-NaturalResources.

La superficie por umbral es una clasificación del modelo, no un inventario de plantas. La suma de probabilidad por área no representa fracción física de cultivo medida. No se extrapola a zonas sin cobertura. No se crean registros ficticios.

Estado: inicialización; integración central, validación territorial y publicación de resultados reales por completar. Descargas pausadas.
