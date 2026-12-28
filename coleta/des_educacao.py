"""Educacao (Inep): Censo Escolar, Censo da Educacao Superior e Ideb.
As bases sao anuais ou bienais e grandes. A rotina so baixa um arquivo quando o Inep publica outro ano ou troca o arquivo
(compara endereco, tamanho e data de modificacao guardados em edu_*.json). Arquivos brutos ficam em raw/ e sao apagados."""
import collections,csv,datetime,io,os,re,shutil,subprocess,sys,time,urllib.error,urllib.request,zipfile
from concurrent.futures import ThreadPoolExecutor
from comum import RAW,grava,le
from des_regiao import COD,COREDE,TODOS
D="https://download.inep.gov.br/"; P="https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados/"
UA={"User-Agent":"PampaEmNumeros/1.0 (+https://github.com/profpalmeira-create/desenvolvimento)"}
COR={m:c for c,ms in COREDE.items() for m in ms}
# tecnico: QT_MAT_PROF_TEC. QT_MAT_PROF nao serve para comparar, porque em 2025 passou a somar a qualificacao profissional do ensino medio
ETAPA=dict(bas="QT_MAT_BAS",inf="QT_MAT_INF",fund="QT_MAT_FUND",med="QT_MAT_MED",tec="QT_MAT_PROF_TEC",eja="QT_MAT_EJA")
INFRA=dict(biblio="IN_BIBLIOTECA_SALA_LEITURA",ciencias="IN_LABORATORIO_CIENCIAS",informatica="IN_LABORATORIO_INFORMATICA",quadra="IN_QUADRA_ESPORTES",banda="IN_BANDA_LARGA")
DESDE=2015   # primeiro ano da serie; o dicionario do Inep define as etapas do mesmo modo em todos os anos desde entao
csv.field_size_limit(10**8)
def num(x):
    x=(x or "").strip()
    return 0 if x in("","-") or x.startswith("88888") else int(float(x))
def regioes(cod): return ["RS"]+([COD[cod],"c:"+COR[COD[cod]],"42"] if cod in COD else [])
def cabeca(url):
    """identidade do arquivo, ou None se ele nao existe; outra falha sobe para a coleta aparecer com erro"""
    for t in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,method="HEAD",headers=UA),timeout=60) as r:
                if "html" in (r.headers.get("Content-Type") or ""): return None
                return dict(url=url,bytes=int(r.headers["Content-Length"]),modificado=r.headers.get("Last-Modified") or "")
        except urllib.error.HTTPError as e:
            if e.code in(403,404,410): return None
            erro=e
        except (OSError,KeyError) as e: erro=e
        time.sleep(10*(t+1))
    raise RuntimeError(f"Inep sem resposta: {erro!r}")
def da_pagina(pag,padrao):
    try:
        with urllib.request.urlopen(urllib.request.Request(P+pag,headers=UA),timeout=60) as r: h=r.read().decode("utf-8","ignore")
        return {m.group(1):m.group(0) for m in re.finditer(padrao,h)}
    except OSError as e: print("pagina do Inep indisponivel, seguem os enderecos conhecidos:",repr(e)[:90]); return {}
def mais_novo(pag,padrao,modelos,ultimo):
    """(ano, arquivo) mais recente, entre a pagina do Inep e os nomes ja usados"""
    hoje=datetime.date.today().year; L=da_pagina(pag,padrao)
    for a in range(hoje,int(ultimo)-1,-1):
        for u in dict.fromkeys([*( [L[str(a)]] if str(a) in L else []),*[D+m.format(a=a) for m in modelos]]):
            c=cabeca(u)
            if c: return str(a),c
    raise RuntimeError("nenhum arquivo do Inep encontrado em "+pag)
def baixa(c,nome,partes=6):
    """em partes simultaneas: numa conexao so o Inep entrega devagar e a rotina estouraria o tempo"""
    os.makedirs(RAW,exist_ok=True); p=os.path.join(RAW,nome); T=c["bytes"]
    if os.path.exists(p) and os.path.getsize(p)==T: return p
    n=partes if T>20_000_000 else 1; t=T//n+1
    def parte(i):
        a,b=i*t,min((i+1)*t,T)-1; q=f"{p}.{i}"
        for v in range(6):
            r=subprocess.run(["curl","-sSfL","--connect-timeout","30","--speed-limit","20000","--speed-time","60","-m","900","-r",f"{a}-{b}","-o",q,c["url"]])
            if r.returncode==0 and os.path.getsize(q)==b-a+1: return q
            time.sleep(10*(v+1))
        raise RuntimeError("arquivo incompleto: "+nome)
    with ThreadPoolExecutor(n) as e: Q=list(e.map(parte,range(n)))
    with open(p,"wb") as f:
        for q in Q:
            with open(q,"rb") as g: shutil.copyfileobj(g,f)
            os.remove(q)
    return p
def tabela(z,trecho):
    n=[x for x in z.namelist() if trecho in os.path.basename(x).lower() and x.lower().endswith(".csv")]
    if len(n)!=1: raise RuntimeError(f"tabela {trecho}: esperava 1 arquivo, achei {len(n)}")
    with z.open(n[0]) as f: ini=f.read(200000)
    try: ini[:199000].decode("utf-8"); cod="utf-8-sig"
    except UnicodeDecodeError as e: cod="utf-8-sig" if e.start>198990 else "latin1"
    return csv.DictReader(io.TextIOWrapper(z.open(n[0]),cod,errors="replace",newline=""),delimiter=";")
def le_escolar(p,a):
    """soma por municipio, COREDE, recorte e Estado; ate 2024 uma tabela so, desde 2025 escola e matricula separadas"""
    M=collections.defaultdict(collections.Counter); E={}; tem=set()
    with zipfile.ZipFile(p) as z:
        sep=any("tabela_matricula" in x.lower() for x in z.namelist())
        def soma(mun,dep,x):
            for r in regioes(mun):
                for k,c in ETAPA.items():
                    q=num(x[c]); M[r][k]+=q; M[r][f"{k}_{dep}"]+=q
        for x in tabela(z,"tabela_escola" if sep else "ed_basica"):
            if x["CO_UF"]!="43": continue
            E[x["CO_ENTIDADE"]]={k:x[k] for k in("CO_MUNICIPIO","TP_DEPENDENCIA",*INFRA.values())}
            if not sep and x["TP_SITUACAO_FUNCIONAMENTO"]=="1":
                soma(x["CO_MUNICIPIO"],x["TP_DEPENDENCIA"],x)
                if num(x["QT_MAT_BAS"]): tem.add(x["CO_ENTIDADE"])
        if sep:
            for x in tabela(z,"tabela_matricula"):
                e=E.get(x["CO_ENTIDADE"])
                if not e: continue
                soma(e["CO_MUNICIPIO"],e["TP_DEPENDENCIA"],x)
                if num(x["QT_MAT_BAS"]): tem.add(x["CO_ENTIDADE"])
    for i in tem:
        for r in regioes(E[i]["CO_MUNICIPIO"]):
            M[r]["esc"]+=1
            for k,c in INFRA.items(): M[r]["i_"+k]+=E[i][c]=="1"
    confere_escolar(M); return {r:dict(sorted(c.items())) for r,c in M.items()}
def confere_escolar(M):
    if set(M)!={"RS","42",*("c:"+c for c in COREDE),*TODOS}: raise RuntimeError("Censo Escolar: faltam municipios")
    for r,c in M.items():
        for k in ETAPA:
            if sum(c.get(f"{k}_{d}",0) for d in(1,2,3,4))!=c[k]: raise RuntimeError(f"Censo Escolar: redes nao fecham com o total, {r}, {k}")
        if not c["bas"] or not c["esc"]: raise RuntimeError("Censo Escolar: municipio zerado, "+r)
    if not 1_500_000<M["RS"]["bas"]<3_000_000: raise RuntimeError("Censo Escolar: total do Estado implausivel")
def escolar():
    """confere o ano mais novo e o anterior, que o Inep ainda pode corrigir, e busca os anos que faltarem na serie"""
    v=le("edu_basica") or dict(anos=[],arquivos={},linhas={}); ult=v["anos"][-1] if v["anos"] else datetime.date.today().year-2
    M=["dados_abertos/microdados_censo_escolar_{a}.zip","dados_abertos/microdados_censo_escolar_{a}_.zip"]
    a,c=mais_novo("censo-escolar",r"https://download\.inep\.gov\.br/[^\"'<> ]*censo_escolar_(20\d\d)[^\"'<> ]*\.zip",M,ult)
    quer={a:c}
    for b in map(str,range(DESDE,int(a))):
        if b in v["anos"] and int(b)<int(a)-1: continue
        q=next((x for x in(cabeca(D+m.format(a=b)) for m in M) if x),None)
        if q: quer[b]=q
        elif b not in v["anos"]: raise RuntimeError("Censo Escolar: falta o arquivo de "+b)
    novo=False
    for a,c in sorted(quer.items()):
        if v["arquivos"].get(a)==c: print("Censo Escolar",a,"sem mudanca"); continue
        p=baixa(c,f"escolar_{a}.zip"); r=le_escolar(p,a); os.remove(p); novo=True
        for k,x in r.items(): v["linhas"].setdefault(k,{})[a]=x
        v["arquivos"][a]=c; print("Censo Escolar",a,r["RS"]["bas"],r["42"]["bas"])
    if novo:
        v["anos"]=sorted(v["arquivos"]); v["arquivos"]={a:v["arquivos"][a] for a in v["anos"]}
        v["linhas"]={k:{a:x[a] for a in v["anos"]} for k,x in sorted(v["linhas"].items())}; grava("edu_basica",v)
def superior():
    v=le("edu_superior") or {}
    a,c=mais_novo("censo-da-educacao-superior",r"https://download\.inep\.gov\.br/[^\"'<> ]*superior_(20\d\d)[^\"'<> ]*\.zip",["microdados/microdados_censo_educacao_superior_{a}.zip","microdados/microdados_censo_da_educacao_superior_{a}.zip"],v.get("ano") or datetime.date.today().year-2)
    if v.get("arquivo")==c: print("Educacao Superior",a,"sem mudanca"); return
    p=baixa(c,"superior.zip"); S=collections.defaultdict(collections.Counter); I=collections.Counter(); br=collections.Counter()
    with zipfile.ZipFile(p) as z:
        for x in tabela(z,"tabela_aluno"):
            n=x["TP_NIVEL_AGREGACAO"]; br[n]+=num(x["QT_MAT"])
            if n!="3" or x["CO_UF_LO"]!="43": continue      # 1 = instituicao, 2 = curso, 3 = local de oferta: somar os tres contaria tres vezes
            q=num(x["QT_MAT"]); mo={"1":"pres","2":"ead","3":"semi"}[x["TP_MODALIDADE_ENSINO"]]
            for r in regioes(x["CO_MUNICIPIO_LO"]): S[r][mo]+=q; S[r]["pub"]+=q*(x["TP_REDE"]=="1")
            if x["CO_MUNICIPIO_LO"] in COD: I[x["SG_IES"] or x["NO_IES"]]+=q
    os.remove(p)
    if br["3"]!=br["1"] or not 300_000<sum(S["RS"][k] for k in("pres","ead","semi"))<1_200_000: raise RuntimeError("Educacao Superior: totais nao conferem")
    grava("edu_superior",dict(ano=a,arquivo=c,linhas={r:dict(x) for r,x in S.items()},ies=I.most_common(12))); print("Educacao Superior",a,dict(S["42"]))
def ideb():
    from python_calamine import CalamineWorkbook as W
    v=le("edu_ideb") or {}; hoje=datetime.date.today().year
    ET=("anos_iniciais","anos_finais","ensino_medio"); U=lambda a:{**{e:D+f"ideb/resultados/divulgacao_{e}_municipios_{a}.zip" for e in ET},"uf":D+f"ideb/resultados/divulgacao_regioes_ufs_ideb_{a}.zip"}
    for a in range(hoje if hoje%2 else hoje-1,int((v.get("anos") or [hoje-4])[-1])-1,-2):
        c={k:cabeca(u) for k,u in U(a).items()}
        if all(c.values()): break
    else: raise RuntimeError("Ideb: nenhum arquivo encontrado")
    if v.get("arquivos")==c: print("Ideb",a,"sem mudanca"); return
    f=lambda x:float(str(x).replace(",",".")) if re.fullmatch(r"\d+([.,]\d+)?",str(x).strip()) else None
    def abas(k):
        p=baixa(c[k],k+".zip")
        with zipfile.ZipFile(p) as z: b=z.read(next(x for x in z.namelist() if x.lower().endswith(".xlsx")))
        os.remove(p); w=W.from_filelike(io.BytesIO(b)); return [(n,w.get_sheet_by_name(n).to_python()) for n in w.sheet_names]
    def cab(t):
        h=next(r for r in t if any(str(x).startswith("VL_OBSERVADO_") for x in r)); return {str(x)[-4:]:i for i,x in enumerate(h) if str(x).startswith("VL_OBSERVADO_") and str(x)[-4:]>="2017"}
    anos=[str(x) for x in range(2017,a+1,2)]; L=collections.defaultdict(dict); RS={}
    REDE=dict(anos_iniciais="Pública",anos_finais="Pública",ensino_medio="Estadual")
    for e in ET:
        t=abas(e)[0][1]; I=cab(t)
        for r in t:
            if str(r[0]).strip()!="RS": continue
            m=COD.get(str(int(float(r[1]))))
            if m and str(r[3]).strip()==REDE[e]: L[m][e]={y:f(r[I[y]]) for y in anos}
    for n,t in abas("uf"):
        e=next((k for k,s in zip(ET,("(AI)","(AF)","(EM)")) if s in n),None)
        if not e: continue
        I=cab(t)
        for r in t:
            if str(r[0]).strip()=="R. G. do Sul" and str(r[1]).split("(")[0].strip()==REDE[e]: RS[e]={y:f(r[I[y]]) for y in anos}
    if set(L)!=set(TODOS) or set(RS)!=set(ET) or any(RS[e][str(a)] is None for e in ET): raise RuntimeError("Ideb: base incompleta")
    if any(x is not None and not 0<x<=10 for m in L.values() for e in m.values() for x in e.values()): raise RuntimeError("Ideb: valor fora da escala")
    grava("edu_ideb",dict(anos=anos,arquivos=c,rs=RS,linhas=L)); print("Ideb",a,RS)
if __name__=="__main__":
    ruim=[]
    for f in(escolar,superior,ideb):
        try: f()
        except Exception as e: ruim.append(f.__name__); print("FALHA",f.__name__,repr(e)[:300],file=sys.stderr); print(f"::warning title=Educacao::{f.__name__}: {repr(e)[:200]}")
    if ruim: raise SystemExit("mantido o ultimo dado de: "+", ".join(ruim))
