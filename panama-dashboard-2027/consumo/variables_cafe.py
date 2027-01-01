"""Variables de estructura y suelo para entrenar un modelo de café con sombra. No dice dónde hay café.
  python variables_cafe.py puntos SALIDA.csv [TERRITORIO]   una fila por punto láser: altura, sombra, hojas, capas, altitud y suelo
  python variables_cafe.py suelo SALIDA.csv [TERRITORIO]    sitio, ph, humedad_pct, carbono_pct: el formato de analysis.mjs de este repositorio
humedad_pct es el agua que el suelo retiene a capacidad de campo según un mapa mundial; no es humedad medida."""
import csv,gzip,hashlib,io,json,os,sys
from urllib.request import urlopen
# Una sola copia de cada tabla, en su repositorio responsable. El catálogo de DeltaX-MRV dice dónde está y cuál es su SHA-256.
CATALOGO=os.environ.get('DELTAX_CATALOGO','https://raw.githubusercontent.com/CarlosVargasM/DeltaX-MRV/main/panama-dashboard-2027/consumo/catalogo.json')
def _baja(u):
    with urlopen(u,timeout=120) as r: return r.read()
def tabla(nombre,territorio=None):
    a=next((x for x in json.loads(_baja(CATALOGO))['archivos'] if x.get('tabla')==nombre),None)
    if a is None: raise KeyError(f'{nombre} no está en el catálogo')
    b=_baja(a['url'])
    if hashlib.sha256(b).hexdigest()!=a['sha256']: raise ValueError('SHA-256 distinto: '+a['url'])
    if a['ruta'].endswith('.gz'): b=gzip.decompress(b)
    return [{k:v or None for k,v in r.items()} for r in csv.DictReader(io.StringIO(b.decode())) if territorio in(None,r['territorio'])]
CAPAS={'0-5':5,'5-15':10,'15-30':15}   # centímetros de cada capa, hasta 30
def suelo(territorio=None):
    o={}
    for r in tabla('openlandmap_perfil',territorio):
        if r['profundidad_cm'] in CAPAS and r['media']: s=o.setdefault(r['territorio'],{}).setdefault(r['variable'],[0,0]); w=CAPAS[r['profundidad_cm']]; s[0]+=w*float(r['media']); s[1]+=w
    return {t:{k:round(a/b,2) for k,(a,b) in v.items()} for t,v in o.items()}
def puntos(territorio=None):
    S=suelo(territorio); o=[]
    for r in tabla('indicadores_por_punto',territorio):
        s=S.get(r['territorio'],{}); o.append(dict(territorio=r['territorio'],fecha=r['fecha'],disparo=r['disparo'],latitud=r['latitud'],longitud=r['longitud'],altura_m=r['altura_m'],sombra=r['cobertura'],hojas_bajo_5m=r['hojas_bajo_5m'],hojas_sobre_5m=r['hojas_sobre_5m'],luz_bajo_sombra=r['luz_bajo_sombra'],capas=r['capas'],altitud_m=r['glo30_m'],ph=s.get('ph'),arcilla_pct=s.get('clay'),arena_pct=s.get('sand'),carbono_g_kg=s.get('soc'),clase_de_campo=None))
    return o
def para_motor(territorio=None): return [dict(sitio=t,ph=s['ph'],humedad_pct=s['fc'],carbono_pct=round(s['soc']/10,3)) for t,s in suelo(territorio).items() if {'ph','fc','soc'}<=set(s)]
if __name__=='__main__':
    if len(sys.argv)<3 or sys.argv[1] not in('puntos','suelo'): raise SystemExit(__doc__)
    F=(puntos if sys.argv[1]=='puntos' else para_motor)(*sys.argv[3:4])
    with open(sys.argv[2],'x',newline='',encoding='utf-8') as h: w=csv.DictWriter(h,F[0]); w.writeheader(); w.writerows(F)
    print(len(F),'filas')
