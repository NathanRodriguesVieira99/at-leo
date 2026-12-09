import argparse
import time
import tracemalloc
from contextlib import redirect_stdout
import os
from kruskal import kruskal


def ler_rede(caminho):
    with open(caminho, encoding='utf-8') as arquivo:
        n, m = map(int, arquivo.readline().split())
        if n < 1 or m < 0:
            raise ValueError('Quantidade inválida de municípios ou conexões.')
        conexoes = []
        for _ in range(m):
            a, b, c = map(int, arquivo.readline().split())
            if not (1 <= a <= n and 1 <= b <= n and c >= 0):
                raise ValueError('Conexão inválida.')
            conexoes.append((a, b, c))
        if arquivo.read().strip():
            raise ValueError("Há conexões além da quantidade declarada.")
    return n, conexoes


def processar(rede, destino, consultas=(), detalhar=True):
    n, conexoes = ler_rede(rede)
    inicio_algoritmo = time.perf_counter()
    selecionadas, custo, historico, uf = kruskal(n, conexoes)
    tempo_algoritmo = time.perf_counter() - inicio_algoritmo
    total = sum(c for a, b, c in conexoes)
    print('=== CONECTA BRASIL ===')
    print('Municípios analisados:', n)
    print('Conexões disponíveis:', len(conexoes))
    print('\nConexões selecionadas:')
    for a, b, c in selecionadas if detalhar else []:
        print(f'{a} - {b} | Custo: {c}')
    print('\nTotal de conexões:', len(selecionadas))
    print('Conexões descartadas:', len(conexoes) - len(selecionadas))
    print('Custo total:', custo)
    if uf.grupos == 1:
        print('Custo de todas as conexões:', total)
        print('Economia obtida:', total - custo)
        print(f'Economia percentual: {(total-custo)/total*100 if total else 0:.2f}%')
        print('Situação: REDE COMPLETAMENTE CONECTADA')
    else:
        print('Situação: PROJETO INVIÁVEL')
        grupos = {}
        for cidade in range(1, n + 1):
            grupos.setdefault(uf.find(cidade), []).append(cidade)
        for grupo in grupos.values():
            print('Grupo:', grupo)
    with open(destino, 'w', encoding='utf-8') as arquivo:
        for a, b, c, grupos, raiz_a, raiz_b, nova_raiz in historico:
            arquivo.write(f'Conexão: {a} - {b}\nCusto: {c}\nGrupos independentes restantes: {grupos}\nGrupos unidos (representantes): {raiz_a} e {raiz_b} -> {nova_raiz}\n\n')
    for a, b in consultas:
        if not (1 <= a <= n and 1 <= b <= n):
            print('Consulta inválida:', a, b)
        else:
            print(f'Consulta {a} - {b}:', 'CONECTADOS' if uf.conectados(a,b) else 'NÃO CONECTADOS')
    return {'municipios': n, 'conexoes': len(conexoes), 'selecionadas': len(selecionadas),
            'descartadas': len(conexoes)-len(selecionadas), 'custo': custo, 'grupos': uf.grupos, 'tempo_algoritmo_s': tempo_algoritmo}


def medir(rede, destino, consultas=(), detalhar=True):
    inicio = time.perf_counter()
    resultado = processar(rede, destino, consultas, detalhar)
    resultado['tempo_s'] = time.perf_counter() - inicio
    tracemalloc.start()
    try:
        with open(os.devnull, "w") as silencio, redirect_stdout(silencio):
            processar(rede, destino, consultas, detalhar)
        _, pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    resultado['pico_mib'] = pico / 1024**2
    n, conexoes = ler_rede(rede)
    tracemalloc.start()
    try:
        saida = kruskal(n, conexoes)
        _, pico_algoritmo = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    resultado['pico_algoritmo_mib'] = pico_algoritmo / 1024**2
    return resultado


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('rede', nargs='?', default='rede.txt')
    parser.add_argument('--historico', default='historico.txt')
    parser.add_argument('--consulta', nargs=2, type=int, action='append', default=[])
    parser.add_argument('--resumo', action='store_true', help='Omite listagens extensas no terminal')
    args = parser.parse_args()
    resultado = medir(args.rede, args.historico, args.consulta, not args.resumo)
    print(f"Tempo total: {resultado['tempo_s']:.6f} s")
    print(f"Pico de memória Python total: {resultado['pico_mib']:.3f} MiB")
    print(f"Tempo do algoritmo: {resultado['tempo_algoritmo_s']:.6f} s")
    print(f"Pico de memória Python do algoritmo: {resultado['pico_algoritmo_mib']:.3f} MiB")


if __name__ == '__main__':
    main()
