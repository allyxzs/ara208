"""CLI do ARA 208: demo, analisar, grafico, serve, --version."""
import json
import sys

from . import __version__
from .core import analisar, demo_texto, formatar, grafico_svg
from .server import servir

USO = """ARA 208 · Apresentações que Conectam — história, slides e presença
Uso: ara208 <comando>
  demo                        demonstração determinística offline
  analisar <arquivo.json>     analisa uma apresentação em JSON
  grafico [arquivo.svg]       gera o gráfico SVG do arco narrativo
  serve                       sobe a página em http://127.0.0.1:2080
  --version                   mostra a versão"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(USO)
        return 0
    comando = argv[0]
    if comando in ("--version", "-v"):
        print(f"ara208 {__version__}")
    elif comando == "demo":
        print(demo_texto(), end="")
    elif comando == "analisar":
        if len(argv) < 2:
            print("uso: ara208 analisar <arquivo.json>", file=sys.stderr)
            return 2
        with open(argv[1], encoding="utf-8") as f:
            apresentacao = json.load(f)
        print(formatar(apresentacao, analisar(apresentacao)), end="")
    elif comando == "grafico":
        svg = grafico_svg()
        if len(argv) >= 2:
            with open(argv[1], "w", encoding="utf-8") as f:
                f.write(svg)
            print("gráfico escrito em", argv[1])
        else:
            print(svg, end="")
    elif comando == "serve":
        servir()
    else:
        print(USO)
        return 2
    return 0
