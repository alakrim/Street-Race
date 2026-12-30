"""Texturas e letreiros da Ladeira do Farol. Rodar na raiz do projeto.
Requer Pillow e NumPy."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

rng = np.random.default_rng(81)
destino = "mundo/farol/"

def calcamento(n=512, colunas=15, linhas=19):
    px, py = n / colunas, n / linhas
    pontos = []
    for j in range(linhas):
        for i in range(colunas):
            pontos.append(((i + 0.5 * (j % 2) + rng.uniform(-.14, .14)) * px,
                           (j + 0.5 + rng.uniform(-.1, .1)) * py))
    pontos = np.array(pontos)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    d1 = np.full((n, n), 1e9, np.float32)
    d2 = d1.copy()
    quem = np.zeros((n, n), np.int32)
    for k, (cx, cy) in enumerate(pontos):
        # Distância que dá a volta nas bordas; pedras mais largas que altas.
        dx = (x - cx + n / 2) % n - n / 2
        dy = (y - cy + n / 2) % n - n / 2
        d = np.maximum(np.abs(dx) / px, np.abs(dy) / py) * .6 + np.hypot(dx / px, dy / py) * .4
        perto = d < d1
        d2 = np.where(perto, d1, np.minimum(d2, d))
        quem = np.where(perto, k, quem)
        d1 = np.where(perto, d, d1)
    altura = np.clip((d2 - d1) * 3.2, 0, 1) ** 0.55
    tons = rng.uniform(.70, 1.04, len(pontos))
    quente = rng.uniform(-.045, .06, len(pontos))
    grao = rng.normal(0, 1, (n, n))
    grao = (grao + np.roll(grao, 1, 0) + np.roll(grao, 1, 1)) / 3
    base = tons[quem] * 168 + grao * 17
    cor = np.stack([base * (1 + quente[quem]), base, base * (1 - quente[quem])], -1)
    junta = np.array([94, 84, 66]) + grao[..., None] * 14
    mistura = np.clip(altura * 2.2, 0, 1)[..., None]
    cor = junta * (1 - mistura) + cor * mistura
    Image.fromarray(np.uint8(np.clip(cor, 0, 255))).save(destino + "pedra_c.jpg", quality=88)
    h = altura * 4.0 + grao * .25
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    normal = np.stack([-gx, gy, np.ones_like(h)], -1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(np.uint8((normal * .5 + .5) * 255)).save(destino + "pedra_n.png", optimize=True)

def azulejo(n=256):
    lado = n // 4
    peca = Image.new("RGB", (lado * 4, lado * 4), "#e9eef0")
    d = ImageDraw.Draw(peca)
    m = lado * 2
    azul, claro = "#1d4f91", "#5c8fc4"
    for cx, cy in [(0, 0), (m * 2, 0), (0, m * 2), (m * 2, m * 2)]:
        d.ellipse([cx - m * .62, cy - m * .62, cx + m * .62, cy + m * .62], outline=azul, width=14)
    d.polygon([(m, m * .3), (m * 1.22, m * .78), (m * 1.7, m), (m * 1.22, m * 1.22),
               (m, m * 1.7), (m * .78, m * 1.22), (m * .3, m), (m * .78, m * .78)], fill=claro, outline=azul)
    d.ellipse([m * .82, m * .82, m * 1.18, m * 1.18], fill=azul)
    im = Image.new("RGB", (n * 2, n * 2))
    bloco = peca.resize((n, n), Image.LANCZOS)
    for i in range(2):
        for j in range(2):
            im.paste(bloco, (i * n, j * n))
    d = ImageDraw.Draw(im)
    for k in range(0, n * 2, n // 4):
        d.line([(k, 0), (k, n * 2)], fill="#a9b0ad", width=2)
        d.line([(0, k), (n * 2, k)], fill="#a9b0ad", width=2)
    im.resize((n, n), Image.LANCZOS).save(destino + "azulejo.png", optimize=True)

def folha(w=512, h=192):
    im = Image.new("RGBA", (w, h), (72, 112, 40, 0))
    d = ImageDraw.Draw(im)
    meio = h / 2
    for k in range(46):
        t = k / 46
        x = 14 + t * (w - 60)
        comp = (h * .48) * math.sin(math.pi * min(.93, t * .82 + .1))
        for lado in (-1, 1):
            tom = int(rng.uniform(-18, 22))
            cor = (64 + tom, 122 + tom, 36 + tom // 2, 255)
            ponta = (x + 52 + rng.uniform(-6, 6), meio + lado * comp)
            d.polygon([(x - 7, meio), (x + 24, meio + lado * comp * .55), ponta, (x + 7, meio)], fill=cor)
    d.line([(0, meio), (w - 8, meio)], fill=(150, 142, 66, 255), width=7)
    im.resize((w // 2, h // 2), Image.LANCZOS).save(destino + "coqueiro.png", optimize=True)

FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

def placa(texto, cor, tinta, tam=(512, 96)):
    im = Image.new("RGB", tam, cor)
    d = ImageDraw.Draw(im)
    d.rectangle([5, 5, tam[0] - 6, tam[1] - 6], outline=tinta, width=3)
    for t in range(int(tam[1] * .7), 10, -1):
        f = ImageFont.truetype(FONTE, t)
        if f.getlength(texto) < tam[0] * .88:
            break
    d.text((tam[0] / 2, tam[1] * .49), texto, font=f, anchor="mm", fill=tinta)
    return im

# A ordem segue a do atlas da Vila Nova: lojas, rumos, setas, nome, lombada.
LETREIROS = [
    ("TAPIOCA DA LÚ", "#f2e2bb", "#8c2f1c"), ("BODEGA DO SEU BIU", "#1f5d73", "#ffe9b0"),
    ("ATELIÊ DO FREVO", "#b5352d", "#fff1d0"), ("CALDINHO & CIA", "#2f6b47", "#fdf3d8"),
    ("POUSADA DO FAROL", "#f6f1e4", "#1d4f91"), ("OFICINA DO GALEGO", "#d99a2b", "#271d14"),
    ("PRAIA DO FAROL  ↗", "#1d4f91", "white"), ("SÍTIO HISTÓRICO  ↑", "#6b4a32", "#fbeed2"),
    ("› › › › › ›", "#f2b233", "#1b1612"), ("‹ ‹ ‹ ‹ ‹ ‹", "#f2b233", "#1b1612"),
    ("LADEIRA DO FAROL", "#f6f1e4", "#1d4f91"), ("L O M B A D A", "#ffb822", "#221e18"),
]

calcamento()
azulejo()
folha()
atlas = Image.new("RGB", (512, len(LETREIROS) * 96))
for i, args in enumerate(LETREIROS):
    atlas.paste(placa(*args), (0, i * 96))
atlas.save(destino + "letreiros.png", optimize=True)
