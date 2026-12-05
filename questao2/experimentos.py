import csv
import platform
from pathlib import Path
from main import medir


def main():
    pasta = Path('resultados')
    pasta.mkdir(exist_ok=True)
    linhas = []
    for nome in ("A", "B", "C", "D"):
        arquivo_rede = 'dados/rede_desconectada.txt' if nome == 'D' else f'dados/rede_{nome}.txt'
        resultado = medir(arquivo_rede, pasta/f'historico_{nome}.txt', detalhar=False)
        linhas.append({'cenario': nome, **resultado})
    with open(pasta/'metricas.csv', 'w', newline='', encoding='utf-8') as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)
    (pasta/'ambiente.txt').write_text(f'Python {platform.python_version()}\n{platform.platform()}\n', encoding='utf-8')


if __name__ == '__main__':
    main()
