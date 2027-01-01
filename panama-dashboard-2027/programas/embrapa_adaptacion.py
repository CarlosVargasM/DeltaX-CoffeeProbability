"""¿Sirven en El Salvador los modelos de café de Embrapa (Caconde, Brasil, 2023)? Prueba con datos que DeltaX ya tiene.
Uso: python embrapa_adaptacion.py <carpeta con hls_fs_lvl1..3.tab> <carpeta de trabajo>   (necesita numpy, pandas y scikit-learn)
Usa las dos variables que existen igual en ambos lugares: NDVI = (NIR-Rojo)/(NIR+Rojo) y NDMI = (NIR-SWIR)/(NIR+SWIR), que Embrapa llama NDWI.
1 Brasil con 24 valores mensuales en vez de 250 por fecha: ¿cuánto se pierde?   2 ¿Están los territorios dentro de lo que el modelo aprendió?
3 Control: los bosques de Ancón y del Parque Natural Metropolitano deben salir como vegetación nativa.   4 ¿Cuántos puntos de campo hacen falta?
No clasifica cafetales de las cooperativas: no hay puntos de campo con qué comprobarlo."""
import sys,json,gzip,numpy as np,pandas as pd; from pathlib import Path
from sklearn.ensemble import RandomForestClassifier as RF; from sklearn.model_selection import RepeatedStratifiedKFold,StratifiedShuffleSplit; from sklearn.metrics import confusion_matrix,cohen_kappa_score,balanced_accuracy_score
B,W=Path(sys.argv[1]),Path(sys.argv[2]); R=Path(__file__).resolve().parent.parent; M=range(1,13)
def brasil(l):
    X=pd.read_csv(B/f'hls_fs_lvl{l}.tab'); o=[]
    for v in('NDVI','NDWI'):
        for m in M: o.append(X[[c for c in X.columns if c.startswith(f'index_{v}_2023_{m:02d}_')]].mean(axis=1).to_numpy())
    f=X[[c for c in X.columns if c.startswith(('index_NDVI_2023','index_NDWI_2023'))]].to_numpy(); return np.array(o).T,X['class'].to_numpy(),f
H=json.load(gzip.open(R/'fuentes/celdas_hist.json.gz')); iv,im=H['indices'].index('NDVI'),H['indices'].index('NDMI')
def territorio(t,a=2023):
    o=[]; 
    for k in(iv,im):
        q=np.array([[np.nan if z is None else z/1000 for z in H['t'][t][f'{a}-{m:02d}'][k]] if f'{a}-{m:02d}' in H['t'][t] else [np.nan]*len(H['celdas'][t]) for m in M],float).T; o.append(q)
    A=np.hstack(o); real=np.isfinite(A).sum(1)
    for r in A:
        for s in(r[:12],r[12:]):   # huecos por nubes: línea recta entre meses, como hizo Embrapa
            g=np.isfinite(s)
            if g.sum()>=6: s[~g]=np.interp(np.flatnonzero(~g),np.flatnonzero(g),s[g])
    ok=np.isfinite(A).all(1); return A[ok],real[ok]
T=sorted(H['celdas']); Z={t:territorio(t) for t in T}; giro=lambda A,k:np.hstack([np.roll(A[:,:12],k,1),np.roll(A[:,12:],k,1)])
def bosque(X,y,s=0,n=300): return RF(n,class_weight=None,random_state=s,n_jobs=3).fit(X,y)
r={'niveles':{},'celdas':{t:[len(H['celdas'][t]),len(Z[t][0]),round(float(Z[t][1].mean()),1) if len(Z[t][0]) else None] for t in T}}
Q={l:brasil(l) for l in(1,2,3)}
for l,(X,y,F) in Q.items():
    c=sorted(set(y)); cv=RepeatedStratifiedKFold(n_splits=5,n_repeats=3,random_state=1); z={}
    for n,D in(('mensual',X),('por_fecha',F)):
        m=np.zeros((len(c),)*2,int); ka=[]; ba=[]; 
        for a,b in cv.split(D,y): p=bosque(D[a],y[a],n=200).predict(D[b]); m+=confusion_matrix(y[b],p,labels=c); ka.append(cohen_kappa_score(y[b],p)); ba.append(balanced_accuracy_score(y[b],p))
        z[n]=dict(acierto=round(float(np.trace(m)/m.sum()),4),kappa=round(float(np.mean(ka)),3),kappa_rango=[round(float(x),3) for x in np.quantile(ka,(.05,.95))],por_clase=[round(float(m[i,i]/m[i].sum()),3) for i in range(len(c))],equilibrado=round(float(np.mean(ba)),3))
    r['niveles'][l]=dict(clases=c,muestras=[int((y==k).sum()) for k in c],**z)
    # área de aplicabilidad (Meyer y Pebesma 2021): distancia a la muestra más parecida, con las variables pesadas por su importancia
    mo=bosque(X,y); w=mo.feature_importances_; mu,sd=X.mean(0),X.std(0); P=(X-mu)/sd*w; d=np.sqrt(((P[:,None]-P[None])**2).sum(-1)); dm=d[np.triu_indices(len(P),1)].mean()
    f=np.zeros(len(y),int)
    for k,(_,b) in enumerate(__import__('sklearn.model_selection',fromlist=['x']).StratifiedKFold(5,shuffle=True,random_state=1).split(X,y)): f[b]=k
    di=np.array([d[i][f!=f[i]].min() for i in range(len(P))])/dm; q1,q3=np.quantile(di,(.25,.75)); u=min(di.max(),q3+1.5*(q3-q1)); r['niveles'][l]['umbral']=round(float(u),3); g=r['niveles'][l]['territorios']={}
    for t in T:
        if not len(Z[t][0]): continue
        for s in(0,6):
            A=giro(Z[t][0],s); E=(A-mu)/sd*w; x=np.array([np.sqrt(((P-e)**2).sum(1)).min() for e in E])/dm; p=mo.predict(A); g.setdefault(t,{})[f'giro{s}']=dict(dentro=round(float((x<=u).mean()),3),clases={k:round(float((p==k).mean()),3) for k in c},mediana=round(float(np.median(x)),2))
# ritmo del año: curva media de NDVI del café de Brasil frente a la de los territorios; correlación según los meses que se corre
X,y,_=Q[3]; cafe=X[y=='cafe',:12].mean(0); r['curva']={'cafe_brasil':[round(float(v),3) for v in cafe]}; r['giro']={}
for t in T:
    if len(Z[t][0]): c=Z[t][0][:,:12].mean(0); r['curva'][t]=[round(float(v),3) for v in c]; r['giro'][t]=[round(float(np.corrcoef(np.roll(c,k),cafe)[0,1]),2) for k in range(12)]
# cuántas muestras: aprendizaje con N por clase, medido sobre lo que no se usó
r['aprendizaje']={}
for l,(X,y,_) in Q.items():
    c,k=np.unique(y,return_counts=True); o=[]
    for n in(5,10,15,20,30,50,80,120,160):
        if n>k.min()*.75: break
        v=[]
        for s in range(20):
            g=np.random.default_rng(s); a=np.concatenate([g.choice(np.flatnonzero(y==q),n,False) for q in c]); b=np.setdiff1d(np.arange(len(y)),a); v.append(balanced_accuracy_score(y[b],bosque(X[a],y[a],s,150).predict(X[b])))
        o.append([n,round(float(np.mean(v)),3),*[round(float(x),3) for x in np.quantile(v,(.05,.95))]])
    r['aprendizaje'][l]=o
(W/'adaptacion.json').write_text(json.dumps(r,ensure_ascii=False)); print(json.dumps({l:{k:v for k,v in z.items() if k!='territorios'} for l,z in r['niveles'].items()},indent=0)); print(r['aprendizaje'])
for t in T:
    if t in r['giro']: print(t,r['celdas'][t],'giro mejor',int(np.argmax(r['giro'][t])),max(r['giro'][t]),[(l,r['niveles'][l]['territorios'][t]['giro0']['dentro'],r['niveles'][l]['territorios'][t]['giro6']['dentro'],r['niveles'][l]['territorios'][t]['giro0']['clases'],r['niveles'][l]['territorios'][t]['giro6']['clases']) for l in(1,3)])
