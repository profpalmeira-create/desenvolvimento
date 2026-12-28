import collections,copy,datetime,json,pathlib,subprocess,sys,tempfile,unittest,unittest.mock
R=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(R/"coleta"))
import valida_dados as v
IND=collections.defaultdict(list)
for f in json.loads((R/"coleta/monitor_fontes.json").read_text(encoding="utf-8")):
    for i in f["indicadores"]: IND[i["arquivo"]].append(i)
J=lambda n:json.loads((R/"site/data"/(n+".json")).read_text(encoding="utf-8"))
NOMES=sorted(p.stem for p in (R/"site/data").glob("*.json") if p.stem not in v.FORA)
class Trava(unittest.TestCase):
    def ok(self,n,novo,velho=None): v.confere(n,novo,J(n) if velho is None else velho,IND[n],datetime.date.today())
    def recusa(self,n,muda,trecho=""):
        o=J(n); muda(o)
        with self.assertRaises(v.Recusado) as e: self.ok(n,o)
        self.assertIn(trecho,str(e.exception))
    def test_dado_atual_passa_em_todos_os_arquivos(self):
        for n in NOMES:
            with self.subTest(n): self.ok(n,J(n))
    def test_arquivo_truncado_vazio_ou_com_nan(self):
        for t in('{"anos":["20','','{"a":NaN}','{"a":Infinity}'):
            with self.assertRaises(v.Recusado): v.carrega(t)
        for n in NOMES:
            with self.subTest(n),self.assertRaises(v.Recusado): v.confere(n,{},J(n))
    def test_municipio_que_some(self):
        for n in NOMES:
            if n in v.SO_QUEM_TEM or n=="des_empresas": continue
            with self.subTest(n): self.recusa(n,lambda o:(o if n=="des_censo" else o["linhas"]).pop("Bagé"),"Bagé")
    def test_unidade_trocada_por_mil(self):
        def mil(o):
            for m,d in o["linhas"].items():
                for k,x in d.items(): d[k]=[None if y is None else y*1000 for y in x]
        for n in("des_pib","des_agro","des_credito","des_cempre"):
            with self.subTest(n): self.recusa(n,mil,"o total passou")
    def test_zeros_no_lugar_de_dado(self):
        def zera(o):
            for m in list(o["linhas"])[:20]: o["linhas"][m]["valor"]=[0]*len(o["anos"])
        self.recusa("des_agro",zera,"perderam o valor")
    def test_ano_que_some(self):
        def tira(o):
            o["anos"].pop(3)
            for d in o["linhas"].values():
                for x in d.values(): x.pop(3)
        self.recusa("des_pib",tira,"periodos que sumiram")
    def test_referencia_que_volta_no_tempo(self):
        self.recusa("des_cad",lambda o:o.update(ate="jan/2026"),"voltou no tempo")
    def test_negativo_inesperado(self):
        self.recusa("des_pop",lambda o:o["linhas"]["Chuí"].update({"2025":-10}),"negativo")
    def test_ano_novo_plausivel_passa_e_absurdo_nao(self):
        def novo(f):
            o=J("edu_basica"); a=o["anos"][-1]; b=str(int(a)+1); o["anos"].append(b)
            for d in o["linhas"].values(): d[b]={k:round(x*f) for k,x in d[a].items()}
            return o
        self.ok("edu_basica",novo(.97))
        with self.assertRaises(v.Recusado): self.ok("edu_basica",novo(3))
    def test_revisao_pequena_passa(self):
        o=J("des_pib")
        for d in o["linhas"].values(): d["pib"][-1]*=1.05
        self.ok("des_pib",o)
    def test_arquivo_ruim_volta_a_versao_do_git_e_o_bom_fica(self):
        with tempfile.TemporaryDirectory() as t:
            t=pathlib.Path(t); g=lambda *a:subprocess.run(["git","-c","user.name=t","-c","user.email=t@t",*a],cwd=t,check=True,capture_output=True)
            (t/"site/data").mkdir(parents=True); (t/"coleta").mkdir(); (t/"coleta/monitor_fontes.json").write_bytes((R/"coleta/monitor_fontes.json").read_bytes())
            for n in("des_pib","des_cad"): (t/f"site/data/{n}.json").write_bytes((R/f"site/data/{n}.json").read_bytes())
            g("init","-q"); g("add","."); g("commit","-qm","x")
            bom=J("des_cad"); bom["linhas"]["Bagé"]["pessoas"]+=1; (t/"site/data/des_cad.json").write_text(json.dumps(bom)); (t/"site/data/des_pib.json").write_text('{"anos":[')
            fora=unittest.mock.patch.dict("os.environ",{"GITHUB_OUTPUT":"","GITHUB_STEP_SUMMARY":""}); fora.start(); self.addCleanup(fora.stop)   # nao escrever na saida da rotina real
            a,b=v.RAIZ,v.DADOS; v.RAIZ,v.DADOS=t,t/"site/data"
            try: r=v.main()
            finally: v.RAIZ,v.DADOS=a,b
            self.assertEqual(list(r),["des_pib"]); self.assertEqual((t/"site/data/des_pib.json").read_bytes(),(R/"site/data/des_pib.json").read_bytes())
            self.assertEqual(json.loads((t/"site/data/des_cad.json").read_text()),bom)
if __name__=="__main__": unittest.main()
