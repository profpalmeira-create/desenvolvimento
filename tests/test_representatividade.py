import json,pathlib,re,unittest
S=pathlib.Path(__file__).resolve().parents[1]/"site"; P=S/"representatividade"
D={f.stem:json.loads(f.read_text(encoding="utf-8")) for f in (P/"dados").glob("*.json")}; T=(P/"index.html").read_text(encoding="utf-8")
ANOS=(2006,2010,2014,2018,2022,2026); CAD={"estadual":55,"federal":31}
class Representatividade(unittest.TestCase):
    def test_eleitos_fecham_com_as_cadeiras(self):
        for c,n in CAD.items():
            for a in ANOS:
                e=[x for x in D["eleitos"] if (x["cargo"],x["ano"])==(c,a)]; g=[x for x in D["regioes"] if (x["cargo"],x["ano"])==(c,a)]; r=next(x for x in D["resumo"] if x["id"]==f"{c}-{a}")
                self.assertEqual((len(e),sum(x["eleitos"] for x in g),r["cadeiras"],r["concentrados"]+r["espalhados"]),(n,)*4,(c,a))
                self.assertAlmostEqual(sum(x["vagas_pop"] for x in g),n,places=2)
                self.assertEqual(sum(x["eleitos_conc"] for x in g),r["concentrados"])
                self.assertTrue(all((x["pct"]>50)==(x["voto"]=="concentrado") for x in e if abs(x["pct"]-50)>.01))
    def test_todos_os_municipios_e_regioes(self):
        for k in("municipios","perfil"): self.assertEqual((len(D[k]),len({x["ibge"] for x in D[k]})),(497,497))
        self.assertEqual((len(D["coredes"]),len({x["rf"] for x in D["regioes"]})),(28,9)); self.assertEqual({x["cod"] for x in D["malha"] if x["tipo"]=="municipio"},{x["ibge"] for x in D["municipios"]})
    def test_votos_de_cada_regiao_somam_100(self):
        for x in D["fluxo"]: self.assertAlmostEqual(sum(v for k,v in x.items() if re.fullmatch(r"rf\d|sem",k)),100,delta=.1)
    def test_percentuais_validos(self):
        for x in D["municipios"]:
            for k,v in x.items():
                if re.match(r"[pc]_|abst",k) and v is not None: self.assertTrue(0<=v<=100,(x["municipio"],k,v))
    def test_neutro_sem_partido_nem_nao_eleito(self):
        for k,l in D.items(): self.assertFalse({c for x in l for c in x}&{"partido","autor","sigla"},k)
        self.assertEqual({k for k,l in D.items() if any("nome" in x for x in l)},{"eleitos"}); self.assertIn("Não identifica partidos nem autores de emendas",T)
    def test_ligacoes_e_datas(self):
        u="desenvolvimento/representatividade/"; self.assertIn(u,(S/"portal/index.html").read_text(encoding="utf-8")); self.assertIn('href="representatividade/"',(S/"index.html").read_text(encoding="utf-8"))
        self.assertRegex(T,r"Última conferência com as fontes: \d\d/\d\d/20\d\d")
if __name__=="__main__": unittest.main()
