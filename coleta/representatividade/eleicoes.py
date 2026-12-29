# Representatividade regional no RS: deputado estadual e federal, 1o turno, 2006 a 2026
# Entradas: TSE (dados abertos), votacao_candidato_munzona e detalhe_votacao_munzona, arquivos do RS;
# tabela oficial de municipios por COREDE e Regiao Funcional (Governo do RS); IBGE, Censos 2010 (tabela 202) e 2022 (tabela 4714).
# Medida p: regiao principal, onde o candidato teve mais votos. Medida c: voto concentrado, mais de 50% dos votos na regiao principal.
import pandas as pd, json, re, unicodedata
import os; from pathlib import Path; AQUI=Path(__file__).resolve().parent; RAIZ=AQUI.parents[1]; D=str(RAIZ/'raw'/'representatividade')+'/'; SAI=RAIZ/'site'/'representatividade'/'dados'
ANOS=(2006,2010,2014,2018,2022,2026); CORTE=50
n=lambda s:re.sub(r'\W','',unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().upper())
def titulo(x): return re.sub(r' (De|Da|Do|Dos|Das|O|E) ',lambda m:m.group(0).lower(),re.sub(r'\s+',' ',x).strip().title()).replace('D Ávila',"D'Ávila")
L=pd.read_csv(AQUI/'regioes.csv',dtype=str); L['k']=L.municipio.map(n)
def censo(f,a): return {s['localidade']['id']:int(s['serie'][a]) for s in json.load(open(D+f))[0]['resultados'][0]['series'] if s['serie'][a].isdigit()}
L['p22']=L.ibge.map(censo('pop.json','2022')); L['p10']=L.ibge.map(censo('pop10.json','2010')).fillna(0).astype(int)
assert len(L)==497 and L.k.is_unique and L.p22.notna().all()
RF=L.set_index('k').rf; COR=L.set_index('k').corede; NOM=L.set_index('k').municipio; RFS=sorted(L.rf.unique()); polo=L.sort_values('p22',ascending=False).drop_duplicates('rf').set_index('rf').municipio
CARGOS={6:('federal',31),7:('estadual',55)}
reg=[];res=[];flu=[];ele=[]; mun=L[['ibge','municipio','corede','rf','k','p22']].rename(columns={'p22':'pop'}).copy(); cor=L.groupby('corede').agg(rf=('rf','first'),municipios=('ibge','size'),pop=('p22','sum'))
for y in ANOS:
    s=str(y)[2:]; f=f'{D}votacao_candidato_munzona_{y}_RS.csv'; h=pd.read_csv(f,sep=';',encoding='latin1',nrows=1)
    V='QT_VOTOS_NOMINAIS_VALIDOS' if 'QT_VOTOS_NOMINAIS_VALIDOS' in h else 'QT_VOTOS_NOMINAIS'
    A=pd.concat([x[x.CD_CARGO.isin([6,7])&(x.NR_TURNO==1)] for x in pd.read_csv(f,sep=';',encoding='latin1',usecols=['NR_TURNO','CD_CARGO','SQ_CANDIDATO','NM_URNA_CANDIDATO','NM_MUNICIPIO',V,'DS_SIT_TOT_TURNO'],chunksize=300000)])
    A['k']=A.NM_MUNICIPIO.map({m:n(m) for m in A.NM_MUNICIPIO.unique()}); assert set(A.k)<=set(L.k) and len(set(L.k)-set(A.k))==(1 if y<2014 else 0)
    A['v']=A[V]; A['rf']=A.k.map(RF); T0=pd.read_csv(f'{D}detalhe_votacao_munzona_{y}_RS.csv',sep=';',encoding='latin1'); T0=T0[T0.CD_CARGO.isin([6,7])&(T0.NR_TURNO==1)].copy(); T0['k']=T0.NM_MUNICIPIO.map(n); T0['rf']=T0.k.map(RF)
    PO=L.groupby('rf')['p10' if y<2018 else 'p22'].sum()   # censo mais proximo da eleicao
    for cg,(cn,cad) in CARGOS.items():
        d=A[A.CD_CARGO==cg].copy(); t=T0[T0.CD_CARGO==cg]; tag=cn[0]+s
        z=d.pivot_table(index='SQ_CANDIDATO',columns='rf',values='v',aggfunc='sum',fill_value=0); tot=z.sum(axis=1); z=z[tot>0]; tot=tot[tot>0]; sh=100*z.div(tot,axis=0)
        P=sh.idxmax(axis=1); X=sh.max(axis=1); d=d[d.SQ_CANDIDATO.isin(P.index)]; d['p']=d.SQ_CANDIDATO.map(P); d['c']=d.p.where(d.SQ_CANDIDATO.map(X)>CORTE,'sem')
        g=d.groupby('SQ_CANDIDATO').agg(nome=('NM_URNA_CANDIDATO','first'),sit=('DS_SIT_TOT_TURNO','first')); g=g[g.sit.str.upper().str.match('ELEITO|MÉDIA')]; assert len(g)==cad,(y,cn,len(g))
        b=d[d.SQ_CANDIDATO.isin(g.index)].groupby(['SQ_CANDIDATO','k']).v.sum().reset_index().sort_values('v',ascending=False).drop_duplicates('SQ_CANDIDATO').set_index('SQ_CANDIDATO')
        g['rf']=P; g['pct']=X; g['conc']=X>CORTE; g['total']=tot; g['municipio']=b.k.map(NOM); g['corede']=b.k.map(COR)
        for q,r in g.iterrows(): ele.append(dict(id=f'{tag}-{q}',cargo=cn,ano=y,nome=titulo(r.nome),rf=r.rf,pct=r.pct,voto='concentrado' if r.conc else 'espalhado',total=int(r.total),municipio=r.municipio))
        N=d.groupby('rf').v.sum(); own={m:d[d[m]==d.rf].groupby('rf').v.sum().reindex(RFS,fill_value=0) for m in 'pc'}; q=t.groupby('rf')[['QT_APTOS','QT_ABSTENCOES']].sum()
        for r in RFS:
            e=int((g.rf==r).sum()); vp=cad*PO[r]/PO.sum()
            reg.append(dict(id=f'{cn}-{y}-{r}',cargo=cn,ano=y,rf=r,polo=polo[r],coredes=', '.join(sorted(L[L.rf==r].corede.unique())),municipios=int((L.rf==r).sum()),eleitos=e,eleitos_conc=int(((g.rf==r)&g.conc).sum()),vagas_pop=vp,dif=e-vp,pop=int(PO[r]),aptos=int(q.QT_APTOS[r]),abst_pct=100*q.QT_ABSTENCOES[r]/q.QT_APTOS[r],nominais=int(N[r]),propria_p=100*own['p'][r]/N[r],propria_c=100*own['c'][r]/N[r]))
        for m in 'pc':
            F=d.pivot_table(index='rf',columns=m,values='v',aggfunc='sum',fill_value=0).reindex(columns=RFS+['sem'],fill_value=0)
            for r in RFS: flu.append({'id':f'{m}-{cn}-{y}-{r}','medida':m,'cargo':cn,'ano':y,'rf':r,**{x.lower():100*F.loc[r,x]/N[r] for x in RFS+['sem']}})
        nom=int(t.QT_VOTOS_NOMINAIS_VALIDOS.sum()); val=nom+int(t.QT_TOTAL_VOTOS_LEG_VALIDOS.sum()); assert nom==int(d.v.sum())
        if y>=2018: assert val==int(t.QT_TOTAL_VOTOS_VALIDOS.sum())
        res.append(dict(id=f'{cn}-{y}',cargo=cn,ano=y,cadeiras=cad,concentrados=int(g.conc.sum()),espalhados=int((~g.conc).sum()),propria_p=100*own['p'].sum()/nom,propria_c=100*own['c'].sum()/nom,abst_pct=100*t.QT_ABSTENCOES.sum()/t.QT_APTOS.sum(),nominais=nom,validos=val,qe=val/cad))
        d['cor']=d.k.map(COR); U=d.groupby('k').v.sum(); W=d.groupby('cor').v.sum()
        for m in 'pc':
            o=d[d[m]==d.rf]; mun[f'{m}_{tag}']=mun.k.map(100*o.groupby('k').v.sum().reindex(U.index,fill_value=0)/U); cor[f'{m}_{tag}']=100*o.groupby('cor').v.sum().reindex(W.index,fill_value=0)/W
        cor['el_'+tag]=g.corede.value_counts(); cor['el_'+tag]=cor['el_'+tag].fillna(0).astype(int)
        if cg==7:
            u=t.groupby('k')[['QT_APTOS','QT_ABSTENCOES']].sum(); mun['abst'+s]=mun.k.map(100*u.QT_ABSTENCOES/u.QT_APTOS)
            if y==2026: mun['aptos26']=mun.k.map(u.QT_APTOS)
def grava(nm,df,c=4): (SAI/f'{nm}.json').write_text(json.dumps(json.loads(pd.DataFrame(df).round(c).to_json(orient='records')),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
grava('resumo',res);grava('regioes',reg);grava('fluxo',flu,2);grava('eleitos',ele,2);grava('municipios',mun.drop(columns='k'),2);grava('coredes',cor.reset_index(),2)
