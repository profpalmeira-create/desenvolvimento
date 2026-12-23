"""FTP dos microdados do Novo Caged (Ministerio do Trabalho e Emprego)."""
import ftplib,time
HOST="ftp.mtps.gov.br"; RAIZ_FTP="/pdet/microdados/NOVO CAGED"
def conecta():
    for t in range(5):
        try:
            f=ftplib.FTP(HOST,timeout=120,encoding="latin-1"); f.login(); return f
        except (OSError,EOFError,ftplib.Error) as e: erro=e; time.sleep(15*(t+1))
    raise SystemExit(f"FTP do MTE inacessivel: {erro!r}")
def baixa(caminho,loc):
    for t in range(6):
        try:
            f=conecta()
            with open(loc,"wb") as o: f.retrbinary("RETR "+caminho,o.write,2**18)
            f.close(); return
        except (OSError,EOFError,ftplib.Error) as e:
            if t==5: raise
            time.sleep(20)
