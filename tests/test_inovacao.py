import pathlib,re,unittest
S=pathlib.Path(__file__).resolve().parents[1]/"site"; T=(S/"inovacao/index.html").read_text(encoding="utf-8")
def cartao(titulo):
    return re.search(r"<strong>([^<]+)</strong><h3>"+re.escape(titulo)+"</h3>",T).group(1)
class Inovacao(unittest.TestCase):
    def test_autoria_e_direitos_em_todas_as_paginas(self):
        for p in("index.html","educacao/index.html","inovacao/index.html","representatividade/index.html"):
            h=(S/p).read_text(encoding="utf-8")
            for x in("Corecon-RS nº 6518","Todos os direitos reservados","blob/main/LICENSE"): self.assertIn(x,h,p)
    def test_pagina_principal_leva_ao_painel(self): self.assertIn('href="inovacao/"',(S/"index.html").read_text(encoding="utf-8"))
    def test_vinte_municipios_e_totais_fecham(self):
        L=re.findall(r'<tr data-status="([^"]+)"><th scope="row">([^<]+)</th><td>[^<]*</td><td>([^<]+)</td><td>([^<]+)</td><td>([^<]+)</td>',T)
        self.assertEqual((len(L),len({x[1] for x in L})),(20,20)); self.assertTrue(all(x[0]==x[2] for x in L))
        n=lambda i:sum(int(x[i]) for x in L if x[i].isdigit())
        self.assertEqual(n(3),int(cartao("Projetos apresentados no IncubaLab"))); self.assertEqual(n(4),int(cartao("Equipes selecionadas")))
        self.assertEqual(sum(x[0]=="Consolidado" for x in L),int(cartao("Ecossistemas citados como consolidados")))
        self.assertEqual(sum(x[0]=="Em formação" for x in L),int(cartao("Ecossistemas citados como em formação")))
    def test_data_da_conferencia(self): self.assertRegex(T,r"Última conferência com as fontes: \d\d/\d\d/20\d\d")
if __name__=="__main__": unittest.main()
