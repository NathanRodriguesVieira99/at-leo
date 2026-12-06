"""Dados sintéticos determinísticos: metade das consultas é desconhecida (total par)."""

import argparse
from pathlib import Path


def gerar(pasta: Path, registros: int, consultas: int):
    if registros < 1 or consultas < 1:
        raise ValueError("As duas quantidades devem ser positivas.")
    pasta.mkdir(parents=True, exist_ok=False)
    with (pasta / "historico.txt").open("w", encoding="utf-8") as arquivo:
        for i in range(registros):
            arquivo.write(f"USR-{i:08X}\n")
    with (pasta / "consultas.txt").open("w", encoding="utf-8") as arquivo:
        for i in range(consultas):
            numero = i // 2
            # Alterna um histórico com um identificador fora do intervalo cadastrado.
            valor = numero % registros if i % 2 == 0 else registros + numero
            arquivo.write(f"USR-{valor:08X}\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pasta", required=True, type=Path)
    parser.add_argument("--registros", type=int, default=2_000_000)
    parser.add_argument("--consultas", type=int, default=500_000)
    args = parser.parse_args()
    gerar(args.pasta, args.registros, args.consultas)
