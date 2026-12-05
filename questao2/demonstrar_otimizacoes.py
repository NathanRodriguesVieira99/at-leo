from time import perf_counter
from union_find import UnionFind

class SemOtimizacao:
    def __init__(self, n):
        self.parent = list(range(n+1))
    def find(self, x):
        while self.parent[x] != x:
            x = self.parent[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.parent[a] = b

def profundidade(pais, x):
    passos = 0
    while pais[x] != x:
        x = pais[x]
        passos += 1
    return passos

def medir(nome, uf, n):
    inicio = perf_counter()
    for i in range(1,n):
        uf.union(i,i+1)
    unioes = perf_counter()-inicio
    profundidade_maxima = max(profundidade(uf.parent,i) for i in range(1,n+1))
    inicio = perf_counter()
    for i in range(1,n+1):
        uf.find(i)
    consultas = perf_counter()-inicio
    print(f'{nome}: profundidade máxima = {profundidade_maxima}')
    print(f'Tempo das uniões: {unioes:.6f} s')
    print(f'Tempo das consultas: {consultas:.6f} s')

def main():
    medir('Sem otimização', SemOtimizacao(1000), 1000)
    medir('Com otimização', UnionFind(1000), 1000)
    exemplo = UnionFind(8)
    exemplo.parent = [0,2,3,4,5,6,7,8,8]
    print('Antes da compressão:', profundidade(exemplo.parent,1))
    exemplo.find(1)
    print('Depois da compressão:', profundidade(exemplo.parent,1))

if __name__ == '__main__':
    main()
