"""Testes do compara-col-A-B.py: python -m pytest test_compara_col_a_b.py
ou simplesmente: python test_compara_col_a_b.py"""
import importlib.util
import os
import unittest

caminho = os.path.join(os.path.dirname(__file__), "compara-col-A-B.py")
spec = importlib.util.spec_from_file_location("compara", caminho)
compara = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compara)


class TestComparar(unittest.TestCase):
    def test_iguais(self):
        r = compara.comparar(["a", "b", "c"], ["a", "b", "c"])
        self.assertTrue(r["iguais"])

    def test_so_em_a_e_so_em_b(self):
        r = compara.comparar(["a", "b"], ["a", "c"])
        self.assertFalse(r["iguais"])
        self.assertEqual(r["so_em_a"], ["b"])
        self.assertEqual(r["so_em_b"], ["c"])

    def test_ordem_diferente(self):
        r = compara.comparar(["a", "b"], ["b", "a"])
        self.assertFalse(r["iguais"])
        self.assertEqual(r["ordem_diferente"], [("a", 1, 2), ("b", 2, 1)])

    def test_duplicadas(self):
        r = compara.comparar(["a", "a"], ["a"])
        self.assertEqual(r["duplicadas_a"], ["a"])




class TestAlertaELog(unittest.TestCase):
    def test_alerta_no_relatorio(self):
        r = compara.comparar(["Col1", "Col2", "comum"], ["comum", "Col3"])
        texto = compara.relatorio("A.csv", ["Col1", "Col2", "comum"],
                                  "B.csv", ["comum", "Col3"], r)
        self.assertIn("alerta! coluna em A e não em B: Col1, Col2", texto)
        self.assertIn("alerta! coluna em B e não em A: Col3", texto)

    def test_sem_alerta_quando_iguais(self):
        r = compara.comparar(["a", "b"], ["a", "b"])
        texto = compara.relatorio("A.csv", ["a", "b"], "B.csv", ["a", "b"], r)
        self.assertNotIn("alerta!", texto)

    def test_main_gera_log_com_alerta(self):
        import tempfile
        with tempfile.TemporaryDirectory() as pasta:
            a = os.path.join(pasta, "A.csv")
            b = os.path.join(pasta, "B.csv")
            log = os.path.join(pasta, "comparacao-colunas.log")
            open(a, "w").write("Col1,Col2,comum\n1,2,3\n")
            open(b, "w").write("comum,Col3\n3,4\n")
            codigo = compara.main([a, b, "--log", log])
            self.assertEqual(codigo, 1)
            conteudo = open(log, encoding="utf-8").read()
            self.assertIn("alerta! coluna em A e não em B: Col1, Col2", conteudo)
            self.assertIn("alerta! coluna em B e não em A: Col3", conteudo)

    def test_main_iguais_log_sem_alerta(self):
        import tempfile
        with tempfile.TemporaryDirectory() as pasta:
            a = os.path.join(pasta, "A.csv")
            log = os.path.join(pasta, "comparacao-colunas.log")
            open(a, "w").write("a,b\n1,2\n")
            codigo = compara.main([a, a, "--log", log])
            self.assertEqual(codigo, 0)
            self.assertNotIn("alerta!", open(log, encoding="utf-8").read())

    def test_main_sem_log(self):
        import tempfile
        with tempfile.TemporaryDirectory() as pasta:
            a = os.path.join(pasta, "A.csv")
            open(a, "w").write("a,b\n1,2\n")
            atual = os.getcwd()
            os.chdir(pasta)
            try:
                compara.main([a, a, "--sem-log"])
                self.assertFalse(os.path.exists("comparacao-colunas.log"))
            finally:
                os.chdir(atual)


if __name__ == "__main__":
    unittest.main()
