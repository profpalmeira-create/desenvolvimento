"""Usinas por municipio (Siga, Aneel). Usina em mais de um municipio tem a potencia dividida em partes iguais entre eles."""
import collections,csv,datetime,io,re,sys
from comum import grava,le
from des_regiao import TODOS,abre,js
N={**{n:n for n in TODOS},"Santana do Livramento":"Sant'Ana do Livramento"}
T={"EOL":"Eólica","UFV":"Solar","UTE":"Térmica","PCH":"Hídrica","CGH":"Hídrica","UHE":"Hídrica"}
API="https://dadosabertos.aneel.gov.br/api/3/action/package_show?id=siga-sistema-de-informacoes-de-geracao-da-aneel"
RECURSO="11ec447d-698d-4ab8-977f-b424d5deee6a"
CSV_OFICIAL="https://dadosabertos.aneel.gov.br/dataset/6d90b77c-c5f5-4d81-bdec-7bc619494bb9/resource/"+RECURSO+"/download/siga-empreendimentos-geracao.csv"
CAMPOS={"DscMuninicpios","DatGeracaoConjuntoDados","MdaPotenciaOutorgadaKw","DscFaseUsina","DscFonteCombustivel","DscOrigemCombustivel","SigTipoGeracao","NomEmpreendimento"}

def obtem_csv():
    """Usa o recurso mensal oficial; se o catalogo falhar, tenta o link direto."""
    url=CSV_OFICIAL
    try:
        pacote=js(API,t=3,espera=5,limite=30)
        if pacote.get("success") is not True:
            raise ValueError("catalogo CKAN sem sucesso")
        # Seleciona pelo identificador oficial, sem confundir a base diaria.
        recurso=next(r for r in pacote["result"]["resources"] if r.get("id")==RECURSO)
        candidato=recurso["url"]
        if not isinstance(candidato,str) or not candidato.startswith("https://dadosabertos.aneel.gov.br/") or not candidato.endswith("/siga-empreendimentos-geracao.csv"):
            raise ValueError("URL do recurso mensal inesperada")
        url=candidato
    except (SystemExit,ValueError,KeyError,TypeError,AttributeError,StopIteration) as erro:
        print(f"ANEEL: catalogo indisponivel ou invalido ({erro}); tentando CSV oficial",file=sys.stderr,flush=True)
    bruto=abre(url,t=3,espera=5,limite=120)
    try: texto=bruto.decode("utf-8-sig")
    except UnicodeDecodeError: texto=bruto.decode("latin1")
    colunas=csv.DictReader(io.StringIO(texto),delimiter=";").fieldnames or []
    if not CAMPOS.issubset(colunas):
        raise SystemExit("ANEEL: estrutura do CSV invalida; mantendo ultimos dados")
    return texto

def main():
    t=obtem_csv()
    S=collections.defaultdict(lambda:collections.defaultdict(float)); rs=collections.Counter(); us=[]; data=""
    for r in csv.DictReader(io.StringIO(t),delimiter=";"):
        if "- RS" not in r["DscMuninicpios"]: continue
        data=r["DatGeracaoConjuntoDados"]; mw=float(r["MdaPotenciaOutorgadaKw"].replace(".","").replace(",","."))/1000; op=r["DscFaseUsina"].startswith("Opera"); f="Carvão" if "mineral" in r["DscFonteCombustivel"].lower() else ("Gás e óleo" if r["DscOrigemCombustivel"].startswith("F") else "Biomassa") if r["SigTipoGeracao"]=="UTE" else T.get(r["SigTipoGeracao"],"Outras")
        mu=[x.rsplit(" - ",1)[0].strip() for x in r["DscMuninicpios"].split(",")]; rs["op" if op else "fut"]+=mw*sum(x.strip().endswith("RS") for x in r["DscMuninicpios"].split(","))/len(mu)
        for x in mu:
            if x in N: S[N[x]][("op|" if op else "fut|")+f]+=mw/len(mu); 
        if any(x in N for x in mu) and mw>=30: us.append(dict(nome=r["NomEmpreendimento"],mw=round(mw,1),fonte=f,fase=r["DscFaseUsina"],municipios=[N.get(x,x) for x in mu]))
    if len(S)<8: raise SystemExit("coleta suspeita")
    data_nova=datetime.date.fromisoformat(data)
    anterior=le("des_energia",{})
    if anterior.get("data"):
        data_anterior=datetime.datetime.strptime(anterior["data"],"%d/%m/%Y").date()
        if data_nova<data_anterior:
            raise SystemExit("ANEEL: fonte anterior aos dados publicados; mantendo ultima base")
    grava("des_energia",dict(data=data_nova.strftime("%d/%m/%Y"),linhas={m:{k:round(v,2) for k,v in d.items()} for m,d in S.items()},rs={k:round(v,1) for k,v in rs.items()},usinas=sorted(us,key=lambda u:-u["mw"])))
    print(data,len(S),dict(rs),{m:dict(d) for m,d in S.items() if m in("Candiota","Bagé","Sant'Ana do Livramento")},len(us))

if __name__=="__main__": main()
