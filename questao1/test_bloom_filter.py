from bitarray import bitarray
import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from .bloom_filter import (
    BloomFilter,
    DEFINITIVAMENTE_DESCONHECIDO,
    POSSIVELMENTE_CONHECIDO,
    dimensionar,
    marcar_posicao,
    verificar_posicao,
)
from .database import create_history_batch_lookup, create_history_lookup
from .integracao import Metricas, ler_ids, processar_consultas
from .processamento import carregar_historico_no_filtro, executar_configuracao


class TestSentinela(unittest.TestCase):
    def test_marcacao_preserva_vizinhos(self):
        vetor = bitarray(16)
        vetor.setall(0)

        for pos in (7, 8, 14, 14):
            marcar_posicao(vetor, pos)

        self.assertEqual(vetor.count(1), 3)
        self.assertTrue(verificar_posicao(vetor, 7))
        self.assertTrue(verificar_posicao(vetor, 8))
        self.assertTrue(verificar_posicao(vetor, 14))
        self.assertFalse(verificar_posicao(vetor, 9))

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
        indisponivel = Mock(side_effect=TimeoutError("banco indisponível"))
        metricas = Metricas()
        with self.assertRaises(TimeoutError):
            list(processar_consultas(filtro, ["Ana"], indisponivel, metricas))
        self.assertEqual(metricas.falsos_positivos, 0)

    def test_arquivo_utf8(self):
        with TemporaryDirectory() as pasta:
            arq = Path(pasta) / "ids.txt"
            arq.write_bytes("ID-á\r\n\nID-02".encode("utf-8-sig"))
            self.assertEqual(list(ler_ids(arq)), ["ID-á", "ID-02"])

    def test_consulta_definitiva_cassandra(self):
        session = Mock()
        consulta = Mock(name="consulta_preparada")
        session.prepare.return_value = consulta
        session.execute.return_value.one.side_effect = [
            Mock(),
            None,
        ]

        existe = create_history_lookup(session)

        self.assertTrue(existe("USR-8F31A92C"))
        self.assertFalse(existe("USR-DESCONHECIDO"))
        session.prepare.assert_called_once_with(
            "SELECT identificador FROM historico WHERE identificador = ?"
        )
        self.assertEqual(
            session.execute.call_args_list[0].args,
            (consulta, ("USR-8F31A92C",)),
        )

    def test_consulta_definitiva_cassandra_em_lote(self):
        session = Mock()
        consulta = Mock(name="consulta_preparada")
        session.prepare.return_value = consulta
        encontrado = Mock()
        encontrado.one.return_value = Mock()
        ausente = Mock()
        ausente.one.return_value = None

        with patch(
            "questao1.database.execute_concurrent_with_args",
            return_value=iter([(True, encontrado), (True, ausente)]),
        ) as executar:
            buscar = create_history_batch_lookup(session, concurrency=20)
            self.assertEqual(
                list(buscar(["USR-1", "USR-2"])),
                [True, False],
            )

        self.assertEqual(executar.call_args.kwargs["concurrency"], 20)
        self.assertTrue(executar.call_args.kwargs["raise_on_first_error"])

    def test_carregamento_historico_no_filtro(self):
        with TemporaryDirectory() as pasta:
            arq = Path(pasta) / "historico.txt"
            arq.write_text(
                "USR-001\nUSR-002\n\nUSR-003\n",
                encoding="utf-8",
            )
            filtro = BloomFilter(10, 0.01)

            processados = carregar_historico_no_filtro(arq, filtro)

            self.assertEqual(processados, 3)
            for identificador in ("USR-001", "USR-002", "USR-003"):
                self.assertEqual(
                    filtro.consultar(identificador),
                    POSSIVELMENTE_CONHECIDO,
                )

    def test_experimento_gera_detalhes_e_metricas(self):
        with TemporaryDirectory() as pasta:
            pasta = Path(pasta)
            historico = pasta / "historico.txt"
            consultas = pasta / "consultas.txt"
            detalhe = pasta / "detalhes.csv"
            historico.write_text("ID-1\nID-2\nID-3\nID-4\n", encoding="utf-8")
            consultas.write_text(
                "ID-1\nID-2\nID-3\nID-4\nDESCONHECIDO-1\nDESCONHECIDO-2\n",
                encoding="utf-8",
            )
            conhecidos = {"ID-1", "ID-2", "ID-3", "ID-4"}

            resultado = executar_configuracao(
                historico=historico,
                consultas=consultas,
                registros_esperados=4,
                taxa=0.05,
                buscar_em_lote=lambda ids: (identificador in conhecidos for identificador in ids),
                arquivo_detalhado=detalhe,
            )

            self.assertEqual(resultado["consultas_processadas"], 6)
            self.assertEqual(resultado["verificacoes_definitivas"], 4)
            self.assertEqual(resultado["consultas_dispensadas"], 2)
            self.assertEqual(resultado["alarmes_falsos"], 0)
            self.assertEqual(resultado["taxa_observada"], 0)
            self.assertTrue(detalhe.is_file())
            self.assertEqual(len(detalhe.read_text(encoding="utf-8-sig").splitlines()), 7)


if __name__ == "__main__":
    unittest.main()
