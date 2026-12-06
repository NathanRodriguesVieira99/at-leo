import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from .bloom_filter import (BloomFilter, DEFINITIVAMENTE_DESCONHECIDO, POSSIVELMENTE_CONHECIDO,
                           dimensionar, localizar, marcar_posicao, verificar_posicao)
from .integracao import Metricas, ler_ids, processar_consultas


class TestSentinela(unittest.TestCase):
    def test_marcacao_preserva_vizinhos(self):
        vetor = bytearray(2)
        self.assertEqual(localizar(14), (1, 6))
        for pos in (7, 8, 14, 14):
            marcar_posicao(vetor, pos)
        self.assertEqual(list(vetor), [128, 65])
        self.assertFalse(verificar_posicao(vetor, 9))
        self.assertTrue(verificar_posicao(vetor, 14))

    def test_dimensionamento(self):
        for p in (0.05, 0.01, 0.001):
            m, k = dimensionar(2_000_000, p)
            self.assertLessEqual((1 - math.exp(-k * 2_000_000 / m)) ** k, p)
        for n, p in [(0, 0.01), (10, 0), (10, 1)]:
            with self.assertRaises(ValueError):
                dimensionar(n, p)

    def test_sem_falsos_negativos_nas_tres_configuracoes(self):
        for p in (0.05, 0.01, 0.001):
            filtro = BloomFilter(5000, p)
            filtro.inserir_lote(f"ID-ç-{i}" for i in range(5000))
            for item, classe in filtro.consultar_lote(f"ID-ç-{i}" for i in range(5000)):
                self.assertEqual(classe, POSSIVELMENTE_CONHECIDO, item)

    def test_consulta_real_so_quando_necessaria(self):
        filtro = BloomFilter(1, 0.9)
        # Um bit e uma função: após a primeira inserção qualquer outro ID colide.
        self.assertEqual(filtro.total_bits, 1)
        metricas = Metricas()
        def existe(item):
            chamadas.append(item)
            return item == "Ana"
        chamadas = []
        antes = list(processar_consultas(filtro, ["Leo"], existe, metricas))
        self.assertEqual(antes[0][1:], (DEFINITIVAMENTE_DESCONHECIDO, "DISPENSADA"))
        filtro.inserir("Ana")
        depois = list(processar_consultas(filtro, ["Ana", "Bia"], existe, metricas))
        self.assertEqual([r[2] for r in depois], ["ENCONTRADO", "NÃO_ENCONTRADO"])
        self.assertEqual(chamadas, ["Ana", "Bia"])
        self.assertEqual(metricas.taxa_observada, 0.5)

    def test_falha_do_banco_nao_e_ausencia(self):
        filtro = BloomFilter(10, 0.01)
        filtro.inserir("Ana")
        def indisponivel(item):
            raise TimeoutError("banco indisponível")
        metricas = Metricas()
        with self.assertRaises(TimeoutError):
            list(processar_consultas(filtro, ["Ana"], indisponivel, metricas))
        self.assertEqual(metricas.falsos_positivos, 0)

    def test_arquivo_utf8(self):
        with TemporaryDirectory() as pasta:
            arq = Path(pasta) / "ids.txt"
            arq.write_bytes("ID-á\r\n\nID-02".encode("utf-8-sig"))
            self.assertEqual(list(ler_ids(arq)), ["ID-á", "ID-02"])


if __name__ == "__main__":
    unittest.main()
