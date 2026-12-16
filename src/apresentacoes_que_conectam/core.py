"""Núcleo de análise de apresentações: arco narrativo, ritmo e densidade.

Puro, determinístico e offline — só biblioteca padrão.
"""
import re

# Arco narrativo esperado, na ordem em que uma boa história caminha.
ARCO = ["gancho", "problema", "historia", "dados", "solucao", "chamada"]
ROTULOS_ARCO = {
    "gancho": "Gancho", "problema": "Problema", "historia": "História",
    "dados": "Dados", "solucao": "Solução", "chamada": "Chamada",
}
PALAVRAS_POR_MINUTO = 130  # ritmo confortável de fala em pt-BR

_RE_SEGREDO = re.compile(r"(token|senha|password|secret|api[_-]?key|bearer)\s*[:=]?\s*\S+", re.I)
_RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def mascarar_segredos(texto):
    texto = _RE_SEGREDO.sub(r"\1=•••", texto or "")
    return _RE_EMAIL.sub("•••@•••", texto)


def _limpo(valor):
    return mascarar_segredos(str(valor or "").strip())


def _limitar(n, minimo=0, maximo=100):
    return max(minimo, min(maximo, n))


def analisar(apresentacao):
    """Analisa dict {titulo, publico, duracaoMin, slides:[{titulo,tipo,palavras,roteiroPalavras,visual}]}."""
    duracao = max(0, int(apresentacao.get("duracaoMin") or 0))
    slides = []
    for bruto in apresentacao.get("slides") or []:
        slides.append({
            "titulo": _limpo(bruto.get("titulo")) or "(sem título)",
            "tipo": _limpo(bruto.get("tipo")).lower() or "conteudo",
            "palavras": max(0, int(bruto.get("palavras") or 0)),  # palavras NO slide
            "roteiroPalavras": max(0, int(bruto.get("roteiroPalavras") or 0)),  # palavras faladas
            "visual": bool(bruto.get("visual")),
        })

    total_palavras = sum(s["roteiroPalavras"] or s["palavras"] * 8 for s in slides)
    tempo_fala_min = round(total_palavras / PALAVRAS_POR_MINUTO, 1) if total_palavras else 0.0
    densos = [s for s in slides if s["palavras"] > 60]
    sem_visual = [s for s in slides if not s["visual"]]
    tipos_presentes = [t for t in ARCO if any(s["tipo"] == t for s in slides)]
    tipos_faltando = [t for t in ARCO if t not in tipos_presentes]

    # Ordem do arco: índices dos tipos na sequência dos slides devem crescer.
    indices = [ARCO.index(s["tipo"]) for s in slides if s["tipo"] in ARCO]
    fora_de_ordem = sum(1 for a, b in zip(indices, indices[1:]) if b < a)

    pontos = 100
    pontos -= len(tipos_faltando) * 11
    pontos -= fora_de_ordem * 6
    pontos -= len(densos) * 7
    if slides:
        pontos -= round(len(sem_visual) / len(slides) * 12)
    else:
        pontos -= 55
    if duracao and tempo_fala_min > duracao:
        pontos -= min(25, round((tempo_fala_min - duracao) * 4))
    if duracao and 0 < tempo_fala_min < duracao * 0.4:
        pontos -= 8  # roteiro curto demais para o tempo: vai sobrar silêncio
    if not _limpo(apresentacao.get("publico")):
        pontos -= 8
    if len(slides) > 30:
        pontos -= 8
    pontuacao = _limitar(round(pontos))

    alertas, sugestoes = [], []
    if tipos_faltando:
        nomes = ", ".join(ROTULOS_ARCO[t] for t in tipos_faltando)
        alertas.append(f"Arco narrativo incompleto — falta: {nomes}.")
        sugestoes.append("Complete o arco: gancho → problema → história → dados → solução → chamada.")
    else:
        alertas.append("Arco narrativo completo: do gancho à chamada.")
    if fora_de_ordem:
        alertas.append(f"{fora_de_ordem} quebra(s) na ordem do arco (ex.: solução antes do problema).")
        sugestoes.append("Reordene para a plateia sentir o problema antes de ver a solução.")
    if densos:
        alertas.append(f"{len(densos)} slide(s) denso(s) com mais de 60 palavras — plateia lê, não ouve.")
        sugestoes.append("Slide é cenário, não roteiro: uma ideia e poucas palavras por slide.")
    if duracao and tempo_fala_min > duracao:
        alertas.append(f"Roteiro de ~{tempo_fala_min} min de fala para {duracao} min de palco: vai estourar.")
        sugestoes.append("Corte palavras ou negocie mais tempo; ensaie com cronômetro.")
    elif duracao:
        alertas.append(f"Roteiro de ~{tempo_fala_min} min de fala em {duracao} min de palco.")
    if sem_visual and slides:
        sugestoes.append(f"{len(sem_visual)} slide(s) sem elemento visual: imagem, gráfico ou demonstração seguram a atenção.")
    if not _limpo(apresentacao.get("publico")):
        sugestoes.append("Defina o público em uma frase: quem é, o que já sabe, o que deve fazer depois.")
    if not sugestoes:
        sugestoes.append("Estrutura pronta: ensaie em voz alta e grave para conferir ritmo e presença.")

    return {
        "pontuacao": pontuacao,
        "veredito": _veredito(pontuacao),
        "totalSlides": len(slides),
        "totalPalavras": total_palavras,  # do roteiro falado
        "tempoFalaMin": tempo_fala_min,
        "duracaoMin": duracao,
        "arcoPresente": [ROTULOS_ARCO[t] for t in tipos_presentes],
        "arcoFaltando": [ROTULOS_ARCO[t] for t in tipos_faltando],
        "slidesDensos": len(densos),
        "alertas": alertas,
        "sugestoes": sugestoes,
        "slides": slides,
    }


def _veredito(p):
    if p >= 85:
        return "História pronta para o palco"
    if p >= 65:
        return "Boa estrutura, ajustes finos"
    if p >= 45:
        return "Risco de perder a plateia"
    return "Repensar a história"


def formatar(apresentacao, analise):
    linhas = [
        f"{mascarar_segredos(str(apresentacao.get('titulo') or 'Apresentação'))} — "
        f"{analise['pontuacao']}/100 · {analise['veredito']}",
        f"Público: {_limpo(apresentacao.get('publico')) or '(não definido)'} · "
        f"{analise['totalSlides']} slides · {analise['totalPalavras']} palavras · "
        f"~{analise['tempoFalaMin']} min de fala em {analise['duracaoMin']} min de palco",
        "",
        "Arco narrativo: " + (" → ".join(analise["arcoPresente"]) or "(nenhum)"),
    ]
    if analise["arcoFaltando"]:
        linhas.append("Faltando: " + ", ".join(analise["arcoFaltando"]))
    linhas.append("")
    linhas.append("Slides:")
    for i, s in enumerate(analise["slides"], 1):
        marca = " ⚠ denso" if s["palavras"] > 60 else ""
        linhas.append(f"  {i:2}. [{ROTULOS_ARCO.get(s['tipo'], s['tipo'])}] {s['titulo']} "
                      f"({s['palavras']} palavras no slide, {s['roteiroPalavras']} de roteiro"
                      f"{', visual' if s['visual'] else ''}){marca}")
    linhas.append("")
    linhas.append("Alertas:")
    linhas += [f"  • {x}" for x in analise["alertas"]]
    linhas.append("Sugestões:")
    linhas += [f"  → {x}" for x in analise["sugestoes"]]
    return "\n".join(linhas) + "\n"


# --- demo determinística offline (dados fictícios, referência fixa) ---
DATA_REFERENCIA = "2026-12-16"


def apresentacao_demo():
    return {
        "titulo": "Como reduzimos o retrabalho pela metade (fictícia)",
        "publico": "Lideranças de operações que aprovam o orçamento",
        "duracaoMin": 15,
        "slides": [
            {"titulo": "A sexta-feira que perdemos", "tipo": "gancho", "palavras": 12, "roteiroPalavras": 130, "visual": True},
            {"titulo": "Retrabalho consumia 18 h/semana", "tipo": "problema", "palavras": 28, "roteiroPalavras": 220, "visual": True},
            {"titulo": "A história da equipe de triagem", "tipo": "historia", "palavras": 18, "roteiroPalavras": 460, "visual": True},
            {"titulo": "Números de 90 dias", "tipo": "dados", "palavras": 32, "roteiroPalavras": 320, "visual": True},
            {"titulo": "Novo fluxo em 3 passos", "tipo": "solucao", "palavras": 40, "roteiroPalavras": 360, "visual": True},
            {"titulo": "Piloto em janeiro: precisamos de vocês", "tipo": "chamada", "palavras": 15, "roteiroPalavras": 160, "visual": False},
        ],
    }


def apresentacao_fraca_demo():
    return {
        "titulo": "Atualização do projeto (fictícia)",
        "duracaoMin": 10,
        "slides": [
            {"titulo": "Agenda e histórico completo", "tipo": "conteudo", "palavras": 140, "roteiroPalavras": 300, "visual": False},
            {"titulo": "Detalhes técnicos parte 1", "tipo": "dados", "palavras": 120, "roteiroPalavras": 420, "visual": False},
            {"titulo": "Detalhes técnicos parte 2", "tipo": "dados", "palavras": 110, "roteiroPalavras": 400, "visual": False},
            {"titulo": "Obrigado", "tipo": "conteudo", "palavras": 5, "roteiroPalavras": 20, "visual": False},
        ],
    }


def demo_texto():
    boa, fraca = apresentacao_demo(), apresentacao_fraca_demo()
    return (
        f"ARA 208 · Apresentações que Conectam — demo (referência {DATA_REFERENCIA}, dados fictícios)\n\n"
        f"== História com arco completo ==\n{formatar(boa, analisar(boa))}\n"
        f"== Slides densos sem história (para contraste) ==\n{formatar(fraca, analisar(fraca))}"
    )


def grafico_svg():
    """Gráfico SVG determinístico: altura = tensão do arco, slide a slide."""
    apresentacao = apresentacao_demo()
    analise = analisar(apresentacao)
    tensao = {"gancho": 0.55, "problema": 0.8, "historia": 0.95, "dados": 0.65,
              "solucao": 0.85, "chamada": 1.0}
    cores = ["#c084fc", "#a855f7", "#ec4899", "#f472b6", "#a78bfa", "#f0abfc"]
    pontos, barras = [], []
    for i, s in enumerate(analise["slides"]):
        x = 110 + i * 140
        y = 360 - int(tensao.get(s["tipo"], 0.4) * 240)
        pontos.append(f"{x},{y}")
        barras.append(
            f'<circle cx="{x}" cy="{y}" r="17" fill="{cores[i % len(cores)]}"/>\n'
            f'<text x="{x}" y="398" font-family="sans-serif" font-size="15" fill="#f5d0fe" '
            f'text-anchor="middle">{ROTULOS_ARCO.get(s["tipo"], s["tipo"])}</text>'
        )
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="460" viewBox="0 0 920 460">\n'
        '<rect width="920" height="460" rx="28" fill="#160a24"/>\n'
        '<text x="48" y="64" font-family="sans-serif" font-size="30" font-weight="bold" fill="#fdf4ff">'
        'Apresentações que Conectam — arco narrativo</text>\n'
        f'<text x="48" y="96" font-family="sans-serif" font-size="16" fill="#e9d5ff">demo fictícia · '
        f'{analise["pontuacao"]}/100 · {analise["veredito"]} · ~{analise["tempoFalaMin"]} min de fala</text>\n'
        f'<polyline points="{" ".join(pontos)}" fill="none" stroke="#ec4899" stroke-width="5" '
        'stroke-linecap="round" stroke-linejoin="round"/>\n'
        + "\n".join(barras) + "\n"
        '<text x="48" y="438" font-family="sans-serif" font-size="14" fill="#c084fc">'
        'ARA 208 · local e privado · 127.0.0.1:2080</text>\n</svg>\n'
    )
