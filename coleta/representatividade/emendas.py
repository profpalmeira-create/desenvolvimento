# Emendas parlamentares federais recebidas por prefeituras e fundos municipais do RS, por mandato, e perfil de cidades parecidas
# Entradas: CGU, Portal da Transparencia, EmendasParlamentares_PorFavorecido.csv; IBGE, Censo 2022 (tabela 4714) e PIB municipal 2023 (tabela 5938);
# TSE (municipios.json, gerado por eleicoes.py); Governo do RS, municipios por COREDE e Regiao Funcional.
import pandas as pd, json, re, unicodedata
import os; from pathlib import Path; AQUI=Path(__file__).resolve().parent; RAIZ=AQUI.parents[1]; D=str(RAIZ/'raw'/'representatividade')+'/'; SAI=RAIZ/'site'/'representatividade'/'dados'
VIZ=8
n=lambda s:re.sub(r'\W','',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper())
L=pd.read_csv(AQUI/'regioes.csv',dtype=str); L['k']=L.municipio.map(n)
ser=lambda f,a:{s['localidade']['id']:float(s['serie'][a]) for s in json.load(open(D+f))[0]['resultados'][0]['series']}
L['pop']=L.ibge.map(ser('pop.json','2022')).astype(int); L['pib_pc']=1000*L.ibge.map(ser('pib23.json','2023'))/L['pop']
FX=[('até 5 mil',0,5e3),('5 a 10 mil',5e3,1e4),('10 a 20 mil',1e4,2e4),('20 a 50 mil',2e4,5e4),('50 a 100 mil',5e4,1e5),('mais de 100 mil',1e5,1e9)]
L['faixa']=[next(a for a,x,y in FX if x<p<=y) for p in L['pop']]
e=pd.concat([x[x['UF Favorecido']=='RS'] for x in pd.read_csv(D+'emendas/EmendasParlamentares_PorFavorecido.csv',sep=';',encoding='latin1',dtype=str,chunksize=200000)])
e['v']=pd.to_numeric(e['Valor Recebido'].str.replace('.','',regex=False).str.replace(',','.')); e['am']=e['Ano/Mês'].astype(int); e['k']=e['Município Favorecido'].map(n); assert set(e.k)<=set(L.k)
MU=['Município','Fundo Público da Administração Direta Municipal','Autarquia Municipal','Fundação Pública de Direito Público Municipal','Fundação Pública de Direito Privado Municipal']
m=e[e['Natureza Jurídica'].isin(MU)]
MAND={'2015 a 2018':(201502,201901),'2019 a 2022':(201902,202301),'2023 a 2026':(202302,202612)}
polo=L.sort_values('pop',ascending=False).drop_duplicates('rf').set_index('rf').municipio; em=[];fa=[]
for t,(a,b) in MAND.items():
    q=m[m.am.between(a,b)]; L['v']=L.k.map(q.groupby('k').v.sum()).fillna(0); f=L.groupby('faixa')[['v','pop']].sum(); media=f.v/f['pop']; L['esp']=L.faixa.map(media)*L['pop']; rs=L.v.sum()/L['pop'].sum()
    todos=e[e.am.between(a,b)].v.sum(); print(t,'mi',round(L.v.sum()/1e6,1),'de',round(todos/1e6,1),'negativos',(q.v<0).sum(),'municipios sem',(L.v<=0).sum(),'ultimo mes',q.am.max())
    for r,g in L.groupby('rf'): em.append(dict(id=f'{t}-{r}',mandato=t,rf=r,polo=polo[r],recebido=round(g.v.sum()),por_hab=g.v.sum()/g['pop'].sum(),rs_hab=rs,esperado_hab=g.esp.sum()/g['pop'].sum(),indice=100*g.v.sum()/g.esp.sum()))
    for x,_,_ in FX: fa.append(dict(id=f'{t}-{x}',mandato=t,faixa=x,municipios=int((L.faixa==x).sum()),por_hab=media[x]))
L['em_hab']=L.v/L['pop']; L['em_idx']=100*L.v/L.esp
T=pd.DataFrame(json.load(open(SAI/'municipios.json')))[['ibge','abst26','p_e26','p_f26']]; L=L.merge(T,on='ibge')
MET={'pib_pc':-1,'em_hab':-1,'abst26':1,'p_e26':-1,'p_f26':-1}; pf=[]
for i,r in L.iterrows():
    v=L.drop(i); v=v.assign(d=(v['pop']/r['pop']).where(v['pop']>=r['pop'],r['pop']/v['pop'])).nsmallest(VIZ,'d'); o=dict(ibge=r.ibge,municipio=r.municipio,rf=r.rf,corede=r.corede,pop=int(r['pop']),parecidas=','.join(v.ibge),n_grupo=VIZ+1)
    for c,s in MET.items(): o[c]=r[c]; o['med_'+c]=v[c].median(); o['pos_'+c]=int(((v[c]>r[c]) if s<0 else (v[c]<r[c])).sum()+1)
    pf.append(o)
for nm,x in(('emendas',em),('faixas',fa),('perfil',pf)): (SAI/f'{nm}.json').write_text(json.dumps(json.loads(pd.DataFrame(x).round(2).to_json(orient='records')),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
