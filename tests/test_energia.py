"""Testes offline do coletor SIGA/ANEEL."""
import pathlib
import csv
import io
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"coleta"))
import des_energia as energia

CSV=(";".join(sorted(energia.CAMPOS))+"\n").encode()

class TestANEEL(unittest.TestCase):
    @patch("des_energia.abre", return_value=CSV)
    @patch("des_energia.js")
    def test_catalogo_mensal(self, js, abre):
        js.return_value={"success":True,"result":{"resources":[
            {"id":"diario","url":energia.CSV_OFICIAL.replace("geracao.csv","geracao-diario.csv")},
            {"id":energia.RECURSO,"url":energia.CSV_OFICIAL}]}}
        self.assertEqual(energia.obtem_csv(),CSV.decode())
        self.assertEqual(abre.call_args.args[0],energia.CSV_OFICIAL)

    @patch("des_energia.abre", return_value=CSV)
    @patch("des_energia.js", side_effect=SystemExit("falha TLS"))
    def test_fallback(self, js, abre):
        self.assertEqual(energia.obtem_csv(),CSV.decode())
        self.assertEqual(abre.call_args.args[0],energia.CSV_OFICIAL)

    @patch("des_energia.abre", return_value=b"<html>Erro</html>")
    @patch("des_energia.js", return_value={"success":False})
    @patch("des_energia.grava")
    def test_csv_invalido_nao_grava(self, grava, js, abre):
        with self.assertRaises(SystemExit):
            energia.main()
        grava.assert_not_called()

    def csv_de_teste(self):
        buffer=io.StringIO()
        writer=csv.DictWriter(buffer,fieldnames=sorted(energia.CAMPOS),delimiter=";")
        writer.writeheader()
        for municipio in energia.TODOS[:8]:
            writer.writerow({"DscMuninicpios":municipio+" - RS",
                "DatGeracaoConjuntoDados":"2026-11-01","MdaPotenciaOutorgadaKw":"40.000,00",
                "DscFaseUsina":"Operação","DscFonteCombustivel":"","DscOrigemCombustivel":"",
                "SigTipoGeracao":"EOL","NomEmpreendimento":"Usina de teste"})
        return buffer.getvalue()

    @patch("des_energia.le", return_value={"data":"01/10/2026"})
    @patch("des_energia.grava")
    @patch("des_energia.obtem_csv")
    def test_agregacao_preservada(self, obtem, grava, le):
        obtem.return_value=self.csv_de_teste()
        energia.main()
        nome, dados=grava.call_args.args
        self.assertEqual(nome,"des_energia")
        self.assertEqual(dados["data"],"01/11/2026")
        self.assertEqual(dados["rs"],{"op":320.0})
        self.assertEqual(dados["linhas"]["Bagé"],{"op|Eólica":40.0})
        self.assertEqual(len(dados["usinas"]),8)

    @patch("des_energia.le", return_value={"data":"01/12/2026"})
    @patch("des_energia.grava")
    @patch("des_energia.obtem_csv")
    def test_base_antiga_nao_substitui_atual(self, obtem, grava, le):
        obtem.return_value=self.csv_de_teste()
        with self.assertRaises(SystemExit):
            energia.main()
        grava.assert_not_called()

    @patch("des_energia.abre", side_effect=SystemExit("indisponivel"))
    @patch("des_energia.js", side_effect=SystemExit("falha TLS"))
    @patch("des_energia.grava")
    def test_falha_total_nao_grava(self, grava, js, abre):
        with self.assertRaises(SystemExit):
            energia.main()
        grava.assert_not_called()

if __name__=="__main__":
    unittest.main()
