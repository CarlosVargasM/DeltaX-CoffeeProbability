"""Funciones para integración exclusiva en DeltaX-EarthEngine; sin ejecución automática; producto derivado FDP independiente de las descargas satelitales originales."""
ASSET = "projects/forestdatapartnership/assets/coffee/model_2026a"
YEARS = (2018, 2020, 2022, 2024)
ATTRIBUTION = "Produced by Google for the Forest Data Partnership"

def summarize(ee, geometry, year, threshold):
    """Devuelve objeto EE sin evaluar. Umbral explícito y validado por llamador."""
    if year not in YEARS or not 0 <= threshold <= 1:
        raise ValueError("Año o umbral fuera del intervalo")
    start = ee.Date.fromYMD(year, 1, 1)
    collection = ee.ImageCollection(ASSET).filterDate(start, start.advance(1, "year")).filterBounds(geometry)
    # El llamador central debe verificar collection.size() > 0 antes de evaluar.
    p = collection.select("probability").mosaic()
    area = ee.Image.pixelArea().updateMask(p.mask())
    bands = area.rename("observed_m2").addBands(
        area.multiply(p).rename("probability_weighted_m2")
    ).addBands(area.multiply(p.gte(threshold)).rename("classified_m2"))
    return bands.reduceRegion(reducer=ee.Reducer.sum(), geometry=geometry, scale=10, maxPixels=10**10)

def estimate_plants(classified_ha, density_per_ha):
    """Usar densidad documentada de la fuente o modelo original; resultado estimado, no conteo directo."""
    import math
    if not all(math.isfinite(v) and v >= 0 for v in (classified_ha, density_per_ha)):
        raise ValueError("Valores inválidos")
    return classified_ha * density_per_ha
