"""Trava entre a coleta e a publicacao: compara cada arquivo novo com a ultima versao validada (a que esta no git).
Se o arquivo novo for incoerente, a versao anterior volta e a fonte aparece como falha. Nada e corrigido nem estimado aqui.
Uma mudanca grande e verdadeira so passa depois de conferida: rodar a rotina a mao com o nome do arquivo em "aceitar"."""
import collections,json,math,os,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from des_regiao import COREDE,TODOS
from monitor_fontes import caminho,fim_periodo,referencia
RAIZ=Path(__file__).resolve().parents[1]; DADOS=RAIZ/"site"/"data"
FORA={"status_fontes"}
# variacao aceita da soma dos municipios: (revisao do mesmo periodo, minimo e maximo do periodo novo sobre o anterior)
PADRAO=(.15,.5,2); LIMITE={
 "des_agro":(.15,.25,4),        # seca e preco mudam muito o valor da producao
 "des_fiscal":(.15,.2,5),       # investimento oscila com obras
 "des_comex":(.15,.2,5),"des_energia":(.6,.2,5),"des_credito":(.15,.5,2),
 "edu_basica":(.03,.45,1.6),"edu_ideb":(.05,.7,1.4),"edu_superior":(.4,.6,1.6),"des_pop":(.03,.9,1.1),"des_censo":(.05,.9,1.1),
 "des_cad":(.25,.7,1.4),"des_idese":(.15,.6,1.6),"des_empresas":(.3,.4,2.5),"des_emprego":(.15,.3,3),"des_cempre":(.15,.55,1.8),"des_pib":(.15,.4,2.5)}
ANDAMENTO={"des_credito","des_empresas"}      # o ultimo ano ainda esta em curso: muda a cada coleta
PODE_CAIR={"des_emprego"}                     # janela movel: o periodo mais antigo pode sair
SO_QUEM_TEM={"des_comex","des_energia","edu_superior"}  # so listam municipio com movimento, usina ou curso
class Recusado(ValueError): pass
def carrega(t):
    def nao(x): raise Recusado("numero invalido no arquivo: "+x)
    try: return json.loads(t,parse_constant=nao)
    except json.JSONDecodeError as e: raise Recusado(f"arquivo truncado ou ilegivel ({e.msg})")
def num(v): return isinstance(v,(int,float)) and not isinstance(v,bool)
def cubo(nome,o):
    """{(metrica,periodo):{lugar:valor}} para qualquer arquivo do painel; periodo '' quando nao ha serie"""
    C=collections.defaultdict(dict)
    def poe(m,k,p,v):
        if v is None or num(v): C[str(k),str(p)][m]=v
    if nome=="des_comex":
        for f in("exp","imp"):
            for m,d in o[f]["anual"].items():
                for a,v in d.items(): poe(m,f,a,v)
        for f,d in o["rs"].items():
            for a,v in d.items(): poe("RS","rs_"+f,a,v)
        return C
    if nome=="des_empresas":
        for d in o["cidades"]:
            for k,v in d.items():
                if num(v): poe(d["municipio"],k,"",v)
                elif isinstance(v,dict):
                    for a,x in v.items(): poe(d["municipio"],k,a,x)
        return C
    if nome=="des_energia":
        for m,d in o["linhas"].items(): poe(m,"mw","",sum(d.values()))
        for k,v in o["rs"].items(): poe("RS",k,"",v)
        return C
    L=o if nome=="des_censo" else o["linhas"]; eixo=o.get("anos") or o.get("meses") if isinstance(o,dict) else None
    for m,d in L.items():
        for a,x in d.items():
            if num(x) or x is None: poe(m,a if not str(a).isdigit() else "valor","" if not str(a).isdigit() else a,x)
            elif isinstance(x,list):
                if eixo and len(x)==len(eixo):
                    for p,v in zip(eixo,x): poe(m,a,p,v)
                elif nome!="des_emprego": raise Recusado(f"serie de {m}, {a}, com {len(x)} valores para {len(eixo or [])} periodos")
            elif isinstance(x,dict):
                for k,v in x.items(): poe(m,*((k,a) if str(a).isdigit() else (a,k)),v)
    return C
def lugares(nome,o):
    if nome=="des_empresas": return {d["municipio"] for d in o["cidades"]}
    if nome in SO_QUEM_TEM: return set()
    return set(o if nome=="des_censo" else o["linhas"])
def confere(nome,novo,velho,cfg=(),hoje=None):
    """levanta Recusado com o motivo; velho=None na primeira vez"""
    if not isinstance(novo,dict) or not novo: raise Recusado("arquivo vazio")
    try: N=cubo(nome,novo); lug=lugares(nome,novo)
    except (KeyError,TypeError,AttributeError) as e: raise Recusado(f"estrutura diferente da esperada ({e!r})")
    if not N: raise Recusado("nenhum numero no arquivo")
    if nome not in SO_QUEM_TEM:
        falta=set(TODOS)-lug
        if falta: raise Recusado("faltam municipios: "+", ".join(sorted(falta)[:5]))
    for (k,p),d in N.items():
        if any(v is not None and not math.isfinite(v) for v in d.values()): raise Recusado(f"numero invalido em {k} {p}")
    if velho is None: return
    faltam=[k for k in velho if k not in novo]
    if faltam and nome!="des_censo": raise Recusado("campos que sumiram: "+", ".join(faltam))
    for i in cfg:
        a,b=(fim_periodo(referencia(x,i)) if not i["tipo"].startswith("fixed") else None for x in(novo,velho))
        if a and a<b: raise Recusado(f"{i['nome']}: a referencia voltou no tempo, de {b} para {a}")
        if a and hoje and a.year>hoje.year+1: raise Recusado(f"{i['nome']}: referencia no futuro, {a}")
    V=cubo(nome,velho); rev,lo,hi=LIMITE.get(nome,PADRAO)
    per=lambda C:sorted({p for _,p in C if p}); pn,pv=per(N),per(V); sumiu=[p for p in pv if p not in pn]
    if sumiu and not(nome in PODE_CAIR and max(sumiu)<min(pn)): raise Recusado("periodos que sumiram: "+", ".join(sumiu[:5]))
    if nome in PODE_CAIR and len(pn)<12: raise Recusado("menos de 12 meses")
    def soma(d,L): return sum(d[m] for m in L)
    for (k,p),v in V.items():
        if (k,p) not in N:
            if p in sumiu: continue
            raise Recusado(f"indicador que sumiu: {k} {p}".strip())
        n=N[k,p]; mun=[m for m in v if m!="RS" and not m.startswith(("c:","42"))] or list(v)
        antes=[m for m in mun if v[m]]; perdeu=[m for m in antes if not n.get(m)]
        if len(antes)>=5 and len(perdeu)>max(2,len(antes)*.1) and not(nome in ANDAMENTO and p==pv[-1]): raise Recusado(f"{k} {p}: {len(perdeu)} municipios perderam o valor, como {perdeu[0]}")
        if any(x is not None and x<0 for x in n.values()) and not any(x is not None and x<0 for x in v.values()): raise Recusado(f"{k} {p}: apareceu valor negativo")
        if nome in ANDAMENTO and p==pv[-1]: continue
        for L in([m for m in mun if v[m] is not None and n.get(m) is not None],["RS"] if v.get("RS") and n.get("RS") else []):
            if len(L)<5 and L!=["RS"]: continue
            a,b=soma(v,L),soma(n,L)
            if abs(a)>0 and abs(b/a-1)>rev and not k.startswith("pos_"): raise Recusado(f"{k} {p}: o total passou de {a:,.0f} para {b:,.0f} ({b/a-1:+.0%})")
    for p in [x for x in pn if x not in pv]:
        ant=[x for x in pn if x<p]
        if not ant: continue
        for k in {k for k,q in N if q==p}:
            if (k,ant[-1]) not in N or k.startswith("pos_"): continue
            x,y=N[k,ant[-1]],N[k,p]; L=[m for m in x if m in y and x[m] is not None and y[m] is not None and m!="RS" and not m.startswith(("c:","42"))]
            if any(v is not None and v<0 for v in y.values()) and not any(v is not None and v<0 for (q,_),d in V.items() if q==k for v in d.values()): raise Recusado(f"{k} {p}: apareceu valor negativo")
            if len(L)<10 or p==pn[-1] and nome in ANDAMENTO: continue
            a,b=soma(x,L),soma(y,L)
            if a>1000 and not lo<=b/a<=hi: raise Recusado(f"{k} {p}: total de {b:,.0f} contra {a:,.0f} em {ant[-1]}")
def anterior(nome,ref="HEAD"):
    r=subprocess.run(["git","show",f"{ref}:site/data/{nome}.json"],cwd=RAIZ,capture_output=True)
    return r.stdout if r.returncode==0 else None
def main(aceitar=()):
    import datetime
    cfg=json.loads((RAIZ/"coleta"/"monitor_fontes.json").read_text(encoding="utf-8")); dono={}; ind=collections.defaultdict(list)
    for f in cfg:
        for i in f["indicadores"]: dono[i["arquivo"]]=f["id"]; ind[i["arquivo"]].append(i)
    ruim={}
    for t in DADOS.glob("*.t"): t.unlink()
    nomes={p.stem for p in DADOS.glob("*.json")}|{os.path.basename(x)[:-5] for x in subprocess.run(["git","ls-tree","--name-only","HEAD","site/data/"],cwd=RAIZ,capture_output=True,text=True).stdout.split()}
    for n in sorted(nomes-FORA):
        p=DADOS/(n+".json"); v=anterior(n); t=p.read_bytes() if p.exists() else b""
        if t==v: continue
        try:
            confere(n,carrega(t.decode("utf-8","replace")),carrega(v.decode()) if v else None,ind[n],datetime.date.today()); print("validado:",n)
        except Recusado as e:
            if n in aceitar and t: print("aceito a pedido, apesar de:",n,e); continue
            ruim[n]=str(e); print(f"::error title=Dado recusado::{n}: {e}. Mantida a ultima versao validada.")
            if v: p.write_bytes(v)
            elif p.exists(): p.unlink()
    F=sorted({dono.get(n,n) for n in ruim})
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"],"a") as f: f.write("recusadas="+json.dumps(F)+"\n")
    if os.environ.get("GITHUB_STEP_SUMMARY") and ruim:
        with open(os.environ["GITHUB_STEP_SUMMARY"],"a",encoding="utf-8") as f: f.write("## Dados recusados (mantida a versao anterior)\n"+"".join(f"- {n}: {m}\n" for n,m in ruim.items()))
    return ruim
if __name__=="__main__":
    if main(set(os.environ.get("ACEITAR","").replace(","," ").split())): raise SystemExit(1)
