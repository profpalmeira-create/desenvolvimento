import collections,json,pathlib,sys,unittest
from unittest.mock import patch
R=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R/"coleta"))
import des_educacao as e
J=lambda n:json.loads((R/"site/data"/(n+".json")).read_text(encoding="utf-8"))
class Dados(unittest.TestCase):
    def test_redes_fecham_e_regioes_somam(self):
        b=J("edu_basica")
        for a in b["anos"]:
            M={r:collections.Counter(x[a]) for r,x in b["linhas"].items()}; e.confere_escolar(M)
            for k in("bas","inf","fund","med","tec","eja","fund_4","med_2","eja_3"):
                self.assertEqual(sum(M[m][k] for m in e.TODOS),M["42"][k])
                self.assertEqual(sum(M["c:"+c][k] for c in e.COREDE),M["42"][k])
    def test_total_do_estado_2024_igual_ao_divulgado(self):
        self.assertEqual(J("edu_basica")["linhas"]["RS"]["2024"]["bas"],2227679)
    def test_serie_sem_ano_em_falta_e_igual_a_nota_do_dee(self):
        b=J("edu_basica"); L=b["linhas"]["RS"]; self.assertEqual(b["anos"],[str(a) for a in range(e.DESDE,int(b["anos"][-1])+1)])
        for r in b["linhas"].values(): self.assertEqual(list(r),b["anos"])
        # Nota Tecnica 117 do DEE-RS, tabela 1: total, infantil, fundamental, medio, EJA
        for a,v in {"2015":(2348039,377231,1337697,385200,149871),"2016":(2356624,411362,1338719,357808,157896),"2017":(2342985,425625,1323307,347637,162159),"2018":(2323211,442501,1298736,338065,157097),"2019":(2294325,458003,1280743,335437,136932),"2020":(2242547,445991,1269309,343314,102191),"2021":(2201511,415377,1257992,346363,90235),"2022":(2266494,450603,1263544,365084,94551),"2023":(2272051,466814,1255794,349367,89172),"2024":(2227679,464512,1249669,331216,77226)}.items():
            self.assertEqual(tuple(L[a][k] for k in("bas","inf","fund","med","eja")),v,a)
    def test_ideb(self):
        i=J("edu_ideb"); self.assertEqual(set(i["linhas"]),set(e.TODOS)); self.assertEqual(i["rs"]["anos_finais"]["2025"],5.2)
class Regras(unittest.TestCase):
    def test_total_que_nao_fecha_e_recusado(self):
        b=J("edu_basica"); a=b["anos"][-1]; M={r:collections.Counter(x[a]) for r,x in b["linhas"].items()}; M["Bagé"]["med"]+=1
        with self.assertRaises(RuntimeError): e.confere_escolar(M)
    def test_sem_arquivo_novo_nao_baixa_nem_grava(self):
        b=J("edu_basica"); a=b["anos"][-1]
        with patch.object(e,"mais_novo",return_value=(a,b["arquivos"][a])),patch.object(e,"baixa") as x,patch.object(e,"grava") as g: e.escolar()
        x.assert_not_called(); g.assert_not_called()
    def test_ano_novo_so_busca_o_que_falta(self):
        b=J("edu_basica"); a=b["anos"][-1]; n=str(int(a)+1); falso={r:x[a] for r,x in b["linhas"].items()}; lidos=[]
        cab=lambda u: next((c for c in b["arquivos"].values() if c["url"]==u),None)
        with patch.object(e,"mais_novo",return_value=(n,dict(url="x",bytes=1,modificado=""))),patch.object(e,"cabeca",side_effect=cab),patch.object(e,"baixa",return_value="x"),patch.object(e.os,"remove"),patch.object(e,"le_escolar",side_effect=lambda p,y:lidos.append(y) or falso),patch.object(e,"grava") as g: e.escolar()
        self.assertEqual(lidos,[n]); self.assertEqual(g.call_args[0][1]["anos"],b["anos"]+[n]); self.assertEqual(g.call_args[0][1]["linhas"]["RS"]["2015"],b["linhas"]["RS"]["2015"])
    def test_numero(self): self.assertEqual([e.num(x) for x in("","-","12","12.0","88888")],[0,0,12,12,0])
if __name__=="__main__": unittest.main()
