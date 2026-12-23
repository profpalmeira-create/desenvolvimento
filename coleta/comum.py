"""Funcoes comuns aos coletores."""
import json,os
RAIZ=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS=os.path.join(RAIZ,"site","data"); RAW=os.path.join(RAIZ,"raw")
MESES="jan fev mar abr mai jun jul ago set out nov dez".split()
def grava(nome,obj):
    os.makedirs(DADOS,exist_ok=True); p=os.path.join(DADOS,nome+".json")
    with open(p+".t","w",encoding="utf-8") as f: json.dump(obj,f,ensure_ascii=False,indent=0)
    os.replace(p+".t",p)
def le(nome,padrao=None):
    try:
        with open(os.path.join(DADOS,nome+".json"),encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError: return padrao

def periodo(a,m): return f"jan a {MESES[m-1]}" if m>1 else "jan"
import unicodedata as _u
def sem(s): return _u.normalize("NFD",str(s)).encode("ascii","ignore").decode().upper().strip()
