#!/usr/bin/env python3
"""Gera print.png e demo.gif do ARA 208 (PIL): palco roxo/rosa, slide herói e arco."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(ROOT, "assets")
W, H = 1200, 750
ROXO, ROSA, SOFT, MUTED = (168,85,247), (236,72,153), (253,244,255), (233,213,255)

def fonte(tam, bold=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, tam) if os.path.exists(p) else ImageFont.load_default()

def fundo():
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(0, W, 4):
            t = (x / W * 0.55 + y / H * 0.45)
            cor = (int(22 + 37 * t), int(10 + 2 * t), int(36 + 10 * (1 - t)))
            for dx in range(4):
                if x + dx < W:
                    px[x + dx, y] = cor
    return img

SLIDES = [("GANCHO", "A sexta-feira que perdemos"), ("PROBLEMA", "Retrabalho: 18 h/semana"),
          ("HISTÓRIA", "A equipe de triagem"), ("DADOS", "Números de 90 dias"),
          ("SOLUÇÃO", "Novo fluxo em 3 passos"), ("CHAMADA", "Piloto em janeiro")]
TENSAO = [0.55, 0.8, 0.95, 0.65, 0.85, 1.0]

def pill(d, x, y, texto, on=False):
    f = fonte(17, on); tw = d.textlength(texto, font=f)
    d.rounded_rectangle([x, y, x+tw+36, y+38], 19, fill=ROSA if on else (59,10,46),
                        outline=None if on else (160,90,190))
    d.text((x+18, y+8), texto, font=f, fill=(255,255,255) if on else (245,208,254))
    return x + tw + 48

def desenhar(atual=2):
    img = fundo()
    d = ImageDraw.Draw(img, "RGBA")
    x = 56
    for i, t in enumerate(["ARA 208", "História · Slides · Presença", "Local · 127.0.0.1:2080"]):
        x = pill(d, x, 42, t, on=(i == 0))
    d.text((56, 104), "Apresentações que ", font=fonte(50, True), fill=SOFT)
    d.text((56 + d.textlength("Apresentações que ", font=fonte(50, True)), 104), "Conectam", font=fonte(50, True), fill=ROSA)
    # palco com slide herói
    d.rounded_rectangle([56, 190, 760, 520], 28, fill=ROXO)
    d.rounded_rectangle([66, 200, 750, 510], 20, fill=(30,14,46))
    tipo, titulo = SLIDES[atual]
    d.text((104, 248), f"{tipo} · SLIDE {atual+1} DE 6", font=fonte(15, True), fill=(240,171,252))
    # quebra simples do título
    palavras, linhas, linha = titulo.split(), [], ""
    for p in palavras:
        if d.textlength(linha + " " + p, font=fonte(46, True)) > 590 and linha:
            linhas.append(linha); linha = p
        else:
            linha = (linha + " " + p).strip()
    linhas.append(linha)
    for i, l in enumerate(linhas):
        d.text((104, 286 + i * 56), l, font=fonte(46, True), fill=SOFT)
    for i in range(6):
        cx = 640 + i * 20
        d.ellipse([cx, 470, cx+12, 482], fill=ROSA if i == atual else (110,70,140))
    # números grandes
    d.rounded_rectangle([788, 190, 1144, 520], 24, fill=(36,16,51), outline=(130,80,170))
    for i, (num, rot) in enumerate([("98", "pontuação /100"), ("12,7", "min de fala"), ("6", "slides")]):
        y = 222 + i * 100
        d.text((824, y), num, font=fonte(56, True), fill=ROSA if i else (192,132,252))
        d.text((824, y + 64), rot, font=fonte(16), fill=MUTED)
    # arco narrativo
    d.rounded_rectangle([56, 548, 1144, 692], 24, fill=(36,16,51), outline=(130,80,170))
    pts = [(150 + i * 180, 652 - int(TENSAO[i] * 72)) for i in range(6)]
    d.line(pts, fill=ROSA, width=5, joint="curve")
    for i, (cx, cy) in enumerate(pts):
        d.ellipse([cx-13, cy-13, cx+13, cy+13], fill=ROSA if i == atual else (192,132,252))
        d.text((cx, 662), SLIDES[i][0].title(), font=fonte(15), fill=(245,208,254), anchor="ma")
    d.text((56, 712), "ARA 208 · local e privado · seu roteiro não sai daqui", font=fonte(15), fill=(192,132,252))
    return img

os.makedirs(ASSETS, exist_ok=True)
desenhar(2).save(os.path.join(ASSETS, "print.png"))
quadros = [desenhar(i) for i in (0, 1, 2, 3, 4, 5, 5)]
quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True, append_images=quadros[1:],
                duration=650, loop=0)
print("assets gerados: print.png, demo.gif")
