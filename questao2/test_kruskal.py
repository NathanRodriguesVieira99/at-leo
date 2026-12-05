import unittest
from kruskal import kruskal

class TestKruskal(unittest.TestCase):
    def test_exemplo(self):
        n = 7
        conexoes = [(1,2,8),(1,3,5),(2,3,9),(2,4,11),(3,4,7),(3,5,12),(4,5,6),(4,6,10),(5,6,4),(5,7,13),(6,7,3)]
        selecionadas, custo, historico, uf = kruskal(n, conexoes)
        self.assertEqual(custo, 33)
        self.assertEqual(len(selecionadas), 6)
        self.assertEqual(uf.grupos, 1)

    def test_desconectado(self):
        _, custo, _, uf = kruskal(4, [(1, 2, 3), (3, 4, 2)])
        self.assertEqual(custo, 5)
        self.assertEqual(uf.grupos, 2)
        self.assertFalse(uf.conectados(1, 3))

    def test_duplicadas_e_lacos(self):
        selecionadas, custo, _, uf = kruskal(3, [(1,1,1),(1,2,2),(1,2,2),(2,1,5),(2,3,3)])
        self.assertEqual(custo, 5)
        self.assertEqual(len(selecionadas), 2)
        self.assertEqual(uf.grupos, 1)

if __name__ == '__main__':
    unittest.main()
