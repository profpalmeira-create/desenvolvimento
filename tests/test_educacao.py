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
            for k in("bas","fund","med","tec","fund_4","med_2"):
                self.assertEqual(sum(M[m][k] for m in e.TODOS),M["42"][k])
                self.assertEqual(sum(M["c:"+c][k] for c in e.COREDE),M["42"][k])
    def test_total_do_estado_2024_igual_ao_divulgado(self):
        self.assertEqual(J("edu_basica")["linhas"]["RS"]["2024"]["bas"],2227679)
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
    def test_numero(self): self.assertEqual([e.num(x) for x in("","-","12","12.0","88888")],[0,0,12,12,0])
if __name__=="__main__": unittest.main()
