# DeltaX-CoffeeProbability: datos y métodos

- **Territorios**: maestro de cooperativas y geometrías de [DeltaX-MRV](https://github.com/CarlosVargasM/DeltaX-MRV/tree/main/engine).
- **Series mensuales**: `central_archive.py` lee lo que publican DeltaX-MRV (`data/history`) y DeltaX-EarthEngine (`territorial-stock`); no descarga de nuevo las imágenes.
- **Suelo**: valores de [SoilGrids 2.0](https://doi.org/10.5194/soil-7-217-2021) (250 m, seis profundidades, media e intervalo del 90 %, CC BY 4.0) del [archivo central](https://github.com/CarlosVargasM/DeltaX-EarthEngine/blob/main/data/soilgrids/territories.json). El visor y el método de suelo están en [DeltaX-NaturalResources](https://github.com/CarlosVargasM/DeltaX-NaturalResources/tree/main/modules/soil). Son predicciones, no análisis de laboratorio.
- **Modelos de café**: descritos en el [README](README.md), con sus límites. Las simulaciones no son mediciones de la cooperativa.
