# DeltaX – Coffee Probability

Terminal independiente para detectar superficies de café, consultar su evolución anual y estimar población únicamente con densidad de plantación validada.

## Fuente y alcance
- Forest Data Partnership, modelo 2026a, banda probability (0–1), 10 m, cortes 2018, 2020, 2022 y 2024 (último oficial publicado).
- Atribución: Produced by Google for the Forest Data Partnership. CC BY 4.0.
- https://developers.google.com/earth-engine/datasets/catalog/projects_forestdatapartnership_assets_coffee_model_2026a
- El Salvador (SV-01 a SV-25), Perú, República Dominicana y Panamá. Geometrías del maestro canónico, solo lectura.
- El producto derivado FDP es independiente de las descargas de bandas originales de MRV/EarthEngine/LiDAR. Se consulta mediante el motor central, sin duplicar descargas de bandas. Para actualizaciones propias 2025/2026 se reutilizarán datos disponibles de MRV/EarthEngine y un modelo validado; no se atribuirán a Google. No se reactivan motores pausados.

## Componentes
- index.html: terminal web bilingüe, consumo local de resultados reales.
- coffee_engine.py: función de análisis Earth Engine para integrar en el motor central cuando se autorice; no autentica, descarga ni ejecuta por sí sola.
- data/README.md: contrato de publicación de resultados.
- El código anterior de Soil se conserva en la rama legacy-soil-20261216. Soil está integrado en DeltaX-NaturalResources.

La superficie por umbral es una clasificación del modelo, no un inventario de plantas. La suma de probabilidad por área no representa fracción física de cultivo medida. No se extrapola a zonas sin cobertura. No se crean registros ficticios.

Estado (2026-12-26): publicada la probabilidad media de SV-05 en sus 645 parcelas candidatas, casi nula en los cuatro años. Esas parcelas no son el límite de la cooperativa, así que el valor no describe sus cafetales. Faltan los límites reales, un umbral validado y los demás territorios. Descargas pausadas.

## Demostración comparativa autorizada (2026-12-16)
- San Carlos Dos (El Salvador; ID según maestro canónico): café bajo sombra; distinguir cafetos de árboles de sombra. Representar cafetos y dosel superior como clases independientes; no convertir máximos de árboles de sombra en conteo de cafetos.
- Segundo caso: cooperativa con plantación de café a pleno sol, por seleccionar exclusivamente con evidencia documentada de ausencia de sombra en el área del ensayo. No asumir que una cooperativa o parcela cumple esta condición sin verificación. No inventar geometría ni resultados.
- Objetivo de ambos casos: identificación, conteo y representación tridimensional de cafetos/cafetales, diferenciando detección individual comprobada de estimación por superficie y densidad validada. Registrar incertidumbre y limitaciones de observación bajo dosel; no inventar plantas ocultas.
- Son casos de demostración sobre el territorio completo, no reducen el alcance general de cuatro países. Independiente de TreeIntelligence (árboles generales de tres parques de Panamá). Datos comunes únicamente por los archivos centrales autorizados, sin reactivar descargas pausadas por este cambio.

## Entrega conjunta de análisis por cooperativa
Reutilizar los métodos de TreeIntelligence para inventariar los árboles no cafetos dentro de la geometría de cada cooperativa cafetalera, sin trasladar los resultados de los parques de Panamá a El Salvador. Los dos proyectos conservan sus motores y objetivos propios. CoffeeProbability incorpora en su entrega: número de cafetos (conteo validado o estimación identificada), número de árboles no cafetos (conteo validado o candidatos identificados), desglose de árboles por especie con evidencia y grado de confirmación, número sin identificación, fecha de cada fuente, cobertura y representación separada de ambas capas. No deducir especie a partir de altura de copa ni atribuir registros botánicos regionales a individuos sin evidencia. No confundir cafetal (superficie/plantación) con cafeto (individuo). No asumir cero cuando falte observación. El análisis arbóreo debe ejecutarse sobre las mismas geometrías canónicas del maestro, con datos autorizados de MRV/EarthEngine. Los resultados se publican como data/coffee-tree-analysis.json según el contrato. No se reanudan descargas por este cambio.

## Edad y etapa de desarrollo del cafeto
La especie y variedad quedan pendientes de validación fotográfica mediante LEAF/Meta y evidencia de campo cuando la imagen no sea concluyente. La edad se estima mediante evolución histórica, altura, diámetro/volumen de copa, diámetro de tallo, sombra y registros de poda o renovación. Priorizar intervalo de establecimiento observado (ausencia confirmada seguida de nueva plantación confirmada), diferenciando reemplazo de plantas de poda/rebrote. Usar modelos de crecimiento calibrados localmente con edades conocidas para condiciones de sombra y pleno sol, con incertidumbre explícita; prohibido asignar edades fijas por tamaño sin validación. Distinguir edad de planta individual, edad de cohorte y tiempo desde renovación. Conservar resultados nulos cuando falte evidencia. Incorporar distribución de edades y etapas por cooperativa y capa 3D de cafetos cuando haya ubicación individual validada. Referencias metodológicas: https://doi.org/10.3390/rs17183168 ; https://repositorio.ufla.br/items/e645526c-e6ad-4763-b841-23dac1de5bde . No reactivar descargas pausadas.

## PubPlant: referencia genómica
[Consultar Coffea en el catálogo compartido](https://carlosvargasm.github.io/DeltaX-NatureIntelligence/pubplant.html?project=CoffeeProbability&q=Coffea). Referencias de genomas publicados, no prueba de variedad, área, densidad, productividad o resistencia. No modifica los modelos operativos.
