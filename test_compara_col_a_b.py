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


if __name__ == "__main__":
    unittest.main()
