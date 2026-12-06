# Operação Sentinela — Questão 1

O filtro de Bloom reduz as consultas ao banco de dados do histórico. Ele usa um vetor de bits e hashes SHA-256 para classificar cada identificador antes da verificação definitiva.

| Resposta do filtro | Ação |
| --- | --- |
| `DEFINITIVAMENTE_DESCONHECIDO` | Dispensar a consulta ao banco. Pelo menos um dos bits está zerado. |
| `POSSIVELMENTE_CONHECIDO` | Consultar o banco. Todos os bits estão marcados e pode haver um falso positivo. |

Essa garantia depende de carregar todo o histórico antes das consultas e usar o mesmo filtro para inserir e consultar.

## Uso em Python

O módulo requer Python 3.10 ou superior e usa a biblioteca padrão. Execute o exemplo a partir da raiz do repositório.

```python
from questao1.bloom_filter import BloomFilter

filtro = BloomFilter(registros_esperados=2_000_000, taxa=0.01)
identificador = "USR-8F31A92C"

print(filtro.consultar(identificador))  # DEFINITIVAMENTE_DESCONHECIDO
filtro.inserir(identificador)
print(filtro.consultar(identificador))  # POSSIVELMENTE_CONHECIDO
```

O primeiro parâmetro informa quantos registros são esperados no histórico. O segundo define a taxa desejada de falsos positivos. No exemplo, `0.01` representa 1%.

## Testes e dados de exemplo

Execute a suíte de testes na raiz do repositório.

```sh
python -m unittest -v questao1.test_bloom_filter
```

Para gerar um histórico e um lote de consultas, escolha uma pasta de saída que ainda não exista.

```sh
python experimentos/gerar_dados_q1.py --pasta dados_demo --registros 1000 --consultas 200
```

O gerador cria `historico.txt` e `consultas.txt`, com um identificador por linha. Para processá-los, use `ler_ids` com `inserir_lote` e `consultar_lote`. A leitura é feita linha a linha.

## Integração com o Cassandra

A função `processar_consultas` recebe o filtro já carregado, os identificadores de consulta, uma função de busca no banco e um objeto `Metricas`. Ao percorrer os resultados, ela só chama a busca para os identificadores classificados como `POSSIVELMENTE_CONHECIDO`. A função de busca deve devolver `True` para um registro encontrado, `False` para uma ausência confirmada e lançar uma exceção em caso de falha na consulta. [Código da integração](questao1/integracao.py)

## Relatório técnico

O relatório apresenta o dimensionamento do filtro e compara três taxas de falsos positivos (5%, 1% e 0,1%) para 2 milhões de registros e 500 mil consultas. As medições foram realizadas localmente com SQLite na etapa de confirmação. [Abrir o relatório da questão 1 (PDF)](relatorio/relatorio_q1.pdf)
