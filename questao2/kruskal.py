from union_find import UnionFind


def kruskal(n, conexoes):
    uf = UnionFind(n)
    selecionadas = []
    historico = []
    custo = 0
    for a, b, c in sorted(conexoes, key=lambda item: item[2]):
        raiz_a, raiz_b = uf.find(a), uf.find(b)
        if uf.union(raiz_a, raiz_b):
            selecionadas.append((a, b, c))
            custo += c
            historico.append((a, b, c, uf.grupos, raiz_a, raiz_b, uf.find(a)))
            if uf.grupos == 1:
                break
    return selecionadas, custo, historico, uf
