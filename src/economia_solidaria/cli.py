"""CLI do ARA 233: demo, analisar, grafico, serve, --version."""
import json
import sys

from . import __version__, core
from .server import servir

AJUDA = """ARA 233 Economia Solidária — trocas, banco de tempo e consumo coletivo (local)

Uso:
  ara233 demo                      simulação determinística offline
  ara233 analisar <arquivo.json>   saldos, trocas pareadas e rateio do seu JSON
  ara233 grafico [caminho.svg]     gráfico de saldos do banco de horas
  ara233 serve [--porta 2330]      página local em 127.0.0.1
  ara233 --version
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "ajuda"):
        print(AJUDA)
        return 0
    cmd, resto = argv[0], argv[1:]
    try:
        if cmd == "--version":
            print(f"ara233 {__version__}")
        elif cmd == "demo":
            print(core.formatar_texto(core.demo()))
        elif cmd == "analisar":
            if not resto:
                print("informe o arquivo JSON", file=sys.stderr)
                return 2
            with open(resto[0], encoding="utf-8") as f:
                dados = json.load(f)
            print(core.formatar_texto(core.analisar(dados)))
        elif cmd == "grafico":
            destino = resto[0] if resto else "assets/grafico.svg"
            with open(destino, "w", encoding="utf-8") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {destino}")
        elif cmd == "serve":
            porta = 2330
            if "--porta" in resto:
                porta = int(resto[resto.index("--porta") + 1])
            servir(porta)
        else:
            print(f"comando desconhecido: {cmd}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (OSError, ValueError, core.ErroEconomia) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
