<p align="center"><img src="assets/demo.gif" alt="ARA 208 em ação: palco com slide herói e arco narrativo" width="820"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 208" width="120"></p>

# ARA 208 · Apresentações que Conectam

> **História, slides e presença para apresentar.**

Ferramenta **local e privada** (Python, só biblioteca padrão) que analisa a estrutura da sua apresentação: o **arco narrativo** está completo e na ordem? Os slides estão densos demais? O roteiro falado cabe no seu tempo de palco? O servidor escuta só em `127.0.0.1:2080`, sem nuvem e sem telemetria.

## O que ele faz

- **Arco narrativo em 6 atos** — gancho → problema → história → dados → solução → chamada, com alerta do que falta e do que está fora de ordem.
- **Densidade dos slides** — slide com mais de 60 palavras é cenário virando roteiro: a plateia lê em vez de ouvir.
- **Tempo de fala** — estima os minutos do roteiro a ~130 palavras/min e compara com o tempo de palco.
- **Público definido** — sem saber quem ouve e o que deve fazer depois, a nota cai.
- **Página web** em gradiente roxo/rosa escuro, com **palco e slide herói** navegável (setas do teclado também), curva do arco narrativo e números grandes.
- **Segredos mascarados** na saída, caso algo sensível seja colado nos textos.

## Exemplo (saída real da demo)

```console
$ ./bin/ara208 demo
ARA 208 · Apresentações que Conectam — demo (referência 2026-12-16, dados fictícios)

== História com arco completo ==
Como reduzimos o retrabalho pela metade (fictícia) — 98/100 · História pronta para o palco
Público: Lideranças de operações que aprovam o orçamento · 6 slides · 1650 palavras · ~12.7 min de fala em 15 min de palco

Arco narrativo: Gancho → Problema → História → Dados → Solução → Chamada

Slides:
   1. [Gancho] A sexta-feira que perdemos (12 palavras no slide, 130 de roteiro, visual)
   2. [Problema] Retrabalho consumia 18 h/semana (28 palavras no slide, 220 de roteiro, visual)
   3. [História] A história da equipe de triagem (18 palavras no slide, 460 de roteiro, visual)
   4. [Dados] Números de 90 dias (32 palavras no slide, 320 de roteiro, visual)
   5. [Solução] Novo fluxo em 3 passos (40 palavras no slide, 360 de roteiro, visual)
   6. [Chamada] Piloto em janeiro: precisamos de vocês (15 palavras no slide, 160 de roteiro)

Alertas:
  • Arco narrativo completo: do gancho à chamada.
  • Roteiro de ~12.7 min de fala em 15 min de palco.
Sugestões:
  → 1 slide(s) sem elemento visual: imagem, gráfico ou demonstração seguram a atenção.

== Slides densos sem história (para contraste) ==
Atualização do projeto (fictícia) — 4/100 · Repensar a história
```

A demo é determinística e offline, com dados fictícios e data de referência fixa (2026-12-16).

## Como rodar

Requer Python 3.10+ (nada para instalar).

```bash
./bin/ara208 demo                                          # demonstração
./bin/ara208 analisar exemplo/apresentacao-exemplo.json
./bin/ara208 grafico assets/grafico.svg
./bin/ara208 serve                                         # http://127.0.0.1:2080
make check                                                 # testes + diff do gráfico
```

Entrada do `analisar` (JSON): `titulo`, `publico`, `duracaoMin` e `slides[]` com `titulo`, `tipo` (`gancho|problema|historia|dados|solucao|chamada`), `palavras` (no slide), `roteiroPalavras` (faladas) e `visual` — veja `exemplo/apresentacao-exemplo.json`.

## API local

| Rota | Descrição |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara208","porta":2080}` |
| `GET /api/demo` | apresentação fictícia + análise |
| `POST /api/analisar` | corpo JSON da apresentação → análise completa |

## Print e gráfico

<p align="center"><img src="assets/print.png" alt="Print da página do ARA 208" width="820"></p>
<p align="center"><img src="assets/grafico.svg" alt="Gráfico do arco narrativo" width="820"></p>

## Testes

13 testes `unittest` cobrindo núcleo (arco, densidade, tempo de fala, ordem), mascaramento de segredos, determinismo da demo/gráfico e o servidor (health, demo, POST válido/inválido e página).

## Privacidade e limites

Tudo roda localmente; seu roteiro não sai da sua máquina. A pontuação mede **estrutura e ritmo**, não carisma: presença se constrói ensaiando em voz alta — grave-se e confira onde a energia cai.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
