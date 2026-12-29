# Contornos dos municipios e das Regioes Funcionais, em coordenadas de tela. Entrada: IBGE, API de malhas v3, estado 43, qualidade intermediaria
import json, math, pandas as pd
from shapely.geometry import shape
from shapely.ops import unary_union
import os; from pathlib import Path; AQUI=Path(__file__).resolve().parent; RAIZ=AQUI.parents[1]; D=str(RAIZ/'raw'/'representatividade')+'/'; SAI=RAIZ/'site'/'representatividade'/'dados'
L=pd.read_csv(AQUI/'regioes.csv',dtype=str); RFS=sorted(L.rf.unique())
G={f['properties']['codarea']:shape(f['geometry']).buffer(0) for f in json.load(open(D+'malha_ibge.json'))['features']}
bx=unary_union(list(G.values())).bounds; k0=math.cos(math.radians((bx[1]+bx[3])/2)); K=1000/((bx[2]-bx[0])*k0); alt=(bx[3]-bx[1])*K
xy=lambda p:(round((p[0]-bx[0])*k0*K,1),round((bx[3]-p[1])*K,1))
def path(g,tol):
    o=''
    for p in ([g] if g.geom_type=='Polygon' else g.geoms):
        for r in [p.exterior,*p.interiors]:
            q=[]; [q.append(a) for a in map(xy,r.simplify(tol).coords) if not q or a!=q[-1]]
            if len(q)>3: o+='M'+'L'.join(f'{a:g},{b:g}' for a,b in q)+'Z'
    return o
malha=[dict(tipo='municipio',cod=i,rf=r,d=path(G[i],.002),x=None,y=None) for i,r in zip(L.ibge,L.rf)]
for r in RFS:
    u=unary_union([G[i].buffer(.002) for i in L[L.rf==r].ibge]); p=max(u.geoms,key=lambda a:a.area) if u.geom_type!='Polygon' else u; c0=p.representative_point(); a,b=xy((c0.x,c0.y)); malha.append(dict(tipo='rf',cod=r,rf=r,d=path(u,.004),x=a,y=b))
(SAI/'malha.json').write_text(json.dumps([{k:v for k,v in r.items()} for r in malha],ensure_ascii=False,separators=(',',':')),encoding='utf-8')
