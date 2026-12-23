"""Download dos Dados Abertos do CNPJ (Receita Federal)."""
import base64,os,re,subprocess,urllib.request
BASE="https://arquivos.receitafederal.gov.br/public.php/webdav";TOKEN="YggdBLfdninEJX9" # compartilhamento publico da Receita
AUT={"Authorization":"Basic "+base64.b64encode((TOKEN+":").encode()).decode()}
PEDACO=64*2**20
def lista(caminho=""):
    r=urllib.request.Request(f"{BASE}/{caminho}",method="PROPFIND",headers={**AUT,"Depth":"1"})
    return urllib.request.urlopen(r,timeout=90).read().decode()
def ultima_base():
    for m in sorted(set(re.findall(r"/webdav/(20\d\d-\d\d)/",lista())),reverse=True):
        x=lista(m+"/")      # uma consulta por mes, nao uma por arquivo
        if all(f"Estabelecimentos{i}.zip" in x for i in range(10)) and "Simples.zip" in x: return m
    raise SystemExit("nenhuma base completa encontrada")
def baixa(mes,nome,dest,ex):
    u=f"{BASE}/{mes}/{nome}"
    n=int(urllib.request.urlopen(urllib.request.Request(u,method="HEAD",headers=AUT),timeout=90).headers["Content-Length"])
    def um(a):
        i,ini=a; fim=min(ini+PEDACO,n)-1; f=f"{dest}.{i:03d}"
        for _ in range(8):
            subprocess.run(["curl","-sS","--fail","-m","1200","-u",TOKEN+":","-r",f"{ini}-{fim}","-o",f,u])
            if os.path.exists(f) and os.path.getsize(f)==fim-ini+1: return f
        raise RuntimeError(f"falha ao baixar {nome}")
    partes=list(ex.map(um,enumerate(range(0,n,PEDACO))))
    with open(dest,"wb") as o:
        for f in partes:
            with open(f,"rb") as r:
                while b:=r.read(2**22): o.write(b)
            os.remove(f)
