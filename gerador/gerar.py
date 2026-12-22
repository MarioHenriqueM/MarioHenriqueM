"""Gera as cenas em pixel art do README.

Uso:  pip install fonttools && python gerador/gerar.py
Para mudar as falas da abertura, edite FALAS. Para mudar as cores, edite TARDE e NOITE.
Os SVGs saem em ../assets, sem fonte embutida e sem nenhum recurso externo.
"""
from pathlib import Path
from random import Random

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

AQUI = Path(__file__).resolve().parent
SAIDA = AQUI.parent / "assets"

NOME = "Mario Henrique"
FALAS = [  # cada par é uma tela da caixa de diálogo (até uns 45 caracteres por linha)
    ("Que bom ter você aqui. Estudo Ciência", "da Computação em Belém do Pará."),
    ("Resolvo problemas com código e junto", "lógica, IA e narrativa interativa."),
    ("Este perfil é uma conversa.", "Escolha uma fala logo aqui embaixo."),
]
SEGUNDOS_POR_FALA = 7
SEGUNDOS_POR_LETRA = 0.035

NOITE = dict(
    ceu=["#0b1d33", "#112c45", "#1a4459", "#2b616c"], astro="#f3e6c0", nuvem="#1f4a5e", nuvem2="#183c50",
    ilha="#0a2028", rio="#133b4b", rio2="#0f2f3e", brilho="#3d7a80", reflexo="#c9b98a",
    ferro="#41647c", ferro2="#2c485d", ferro3="#7398a9", telha="#587d92", telha2="#385468", janela="#ffbd55", porta="#1b2f40",
    pedra="#5a5c69", pedra2="#40424f", pedra3="#757784", junta="#31333e",
    casco="#d8dcd2", casco2="#c4552f", cabine="#2f7d86", teto="#e3b34c", sombra="#0c2430",
    folha="#1d4f3b", folha2="#143a2e", folha3="#2f6e4b", tronco="#3a2c28", manga="#e8a33d",
    poste="#1a222d", luz="#ffd98a", halo="#ffbd55", halo_op=".16",
    casaco="#1fa08c", casaco2="#157465", pele="#a8714a", calca="#26324d", calca2="#1b253b", tenis="#e9e4d4",
    note="#aeb8bd", note2="#7d888f", tela="#8ff0dd", caixote="#8a5f3b", caixote2="#64432a",
    ave="#12141a", ave2="#2c303b", ave3="#8d8a86", guarda="#e8b23a", guarda2="#b9832a",
    caixa="#0b1626", borda="#f3e6c0", texto="#f7f1de", nome_fundo="#f3e6c0", nome="#0b1626",
    alta="#37b79f", baixa="#e07a43", media="#f3e6c0", grade="#173349",
    chuva=None, estrelas=True,
)
TARDE = dict(
    ceu=["#7d9fa8", "#a3bcb8", "#dccfa6", "#f2bd74"], astro="#fff0c4", nuvem="#67868f", nuvem2="#587681",
    ilha="#4f7560", rio="#b18a57", rio2="#9a7446", brilho="#dcb878", reflexo="#fff0c4",
    ferro="#5c92b2", ferro2="#3f6f8f", ferro3="#a8cddb", telha="#7eabc0", telha2="#54839c", janela="#dff0ee", porta="#28485c",
    pedra="#c2b196", pedra2="#a08e74", pedra3="#ddd0b8", junta="#84745d",
    casco="#fbf7ea", casco2="#c4452f", cabine="#2b8c9a", teto="#efb73e", sombra="#7c5c36",
    folha="#3b8450", folha2="#2a6540", folha3="#5da85f", tronco="#5d4433", manga="#f0a12e",
    poste="#33454f", luz="#f6f0dc", halo="#ffffff", halo_op="0",
    casaco="#148f7d", casaco2="#0d6b5e", pele="#a8714a", calca="#31456f", calca2="#243455", tenis="#fffaf0",
    note="#dfe5e6", note2="#9aa6ab", tela="#c8fff4", caixote="#a8754a", caixote2="#7c5333",
    ave="#1d1f26", ave2="#3b404c", ave3="#97928c", guarda="#f2b632", guarda2="#c98a1f",
    caixa="#fbfdf9", borda="#1f4557", texto="#173341", nome_fundo="#1f4557", nome="#fbfdf9",
    alta="#148f7d", baixa="#cf5f2a", media="#1f4557", grade="#dfe9e6",
    chuva="#e9f4f2", estrelas=False,
)


# ---------------------------------------------------------------- tela de pixels
class Tela:
    """Grade de pixels que vira <path>, um por cor, juntando vizinhos em retângulos."""

    def __init__(self, largura, altura):
        self.w, self.h, self.p = largura, altura, {}

    def px(self, x, y, cor):
        if 0 <= x < self.w and 0 <= y < self.h:
            if cor is None:
                self.p.pop((x, y), None)
            else:
                self.p[(x, y)] = cor

    def ret(self, x, y, w, h, cor):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, cor)

    def sprite(self, x, y, linhas, cores):
        for j, linha in enumerate(linhas):
            for i, c in enumerate(linha):
                if c in cores:
                    self.px(x + i, y + j, cores[c])

    def disco(self, cx, cy, r, cor):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.px(x, y, cor)

    def svg(self):
        resto, partes = dict(self.p), {}
        for y in range(self.h):
            for x in range(self.w):
                cor = resto.get((x, y))
                if cor is None:
                    continue
                w = 1
                while resto.get((x + w, y)) == cor:
                    w += 1
                h = 1
                while all(resto.get((x + i, y + h)) == cor for i in range(w)):
                    h += 1
                for j in range(h):
                    for i in range(w):
                        del resto[(x + i, y + j)]
                partes.setdefault(cor, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in partes.items())


# ---------------------------------------------------------------- texto em curvas
_fonte = TTFont(AQUI / "fonte" / "Jersey10-Regular.ttf")
_mapa, _glifos, _CEL = _fonte.getBestCmap(), _fonte.getGlyphSet(), 75


def avancos(texto):
    return [_glifos[_mapa[ord(c)]].width / _CEL for c in texto]


def largura(texto):
    return sum(avancos(texto))


def escrever(texto, x, y, cor):
    """Texto como <path>: aparece igual em qualquer computador, com ou sem a fonte."""
    d = []
    for c, a in zip(texto, avancos(texto)):
        caneta = SVGPathPen(_glifos, ntos=lambda v: f"{v:g}")
        _glifos[_mapa[ord(c)]].draw(TransformPen(caneta, (1 / _CEL, 0, 0, -1 / _CEL, x, y)))
        d.append(caneta.getCommands())
        x += a
    return f'<path fill="{cor}" d="{"".join(d)}"/>'


# ---------------------------------------------------------------- peças da cena
def ceu(t, c, ate):
    """Quatro faixas de cor com pontilhado na passagem de uma para a outra."""
    cores, faixa = c["ceu"], ate / 4
    bayer = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]
    for y in range(ate):
        pos = y / faixa
        k, f = min(int(pos), 3), pos - int(pos)
        f = max(0, (f - 0.62) / 0.38)
        for x in range(t.w):
            prox = f * 16 > bayer[y % 4][x % 4] + 0.5
            t.px(x, y, cores[min(k + prox, 3)])


def nuvem(t, x, y, w, c):
    t.ret(x, y, w, 3, c["nuvem"])
    t.ret(x + w // 6, y - 3, w // 2, 3, c["nuvem"])
    t.ret(x + w // 3, y - 5, w // 4, 2, c["nuvem"])
    t.ret(x + 4, y + 3, w - 10, 1, c["nuvem2"])
    t.ret(x + 2, y + 2, w - 4, 1, c["nuvem2"])


def torre(t, x, topo, base, meia, c):
    """Torre do Mercado de Ferro: corpo estreito, beiral e telhado de chapéu pontudo."""
    alt = 17 if meia > 6 else 12
    t.ret(x, topo - 4, 1, 4, c["telha2"])
    for j in range(alt):
        m = max(0, round(meia * (j / (alt - 1)) ** 1.55))
        t.ret(x - m, topo + j, 2 * m + 1, 1, c["telha"])
        t.ret(x + (m + 1) // 2, topo + j, m - (m + 1) // 2 + 1, 1, c["telha2"])
        if j % 3 == 2 and m > 2:
            t.px(x - m // 2, topo + j, c["ferro3"])
    y = topo + alt
    t.ret(x - meia - 1, y, 2 * meia + 3, 1, c["ferro3"])
    t.ret(x - meia + 1, y + 1, 2 * meia - 1, base - y - 1, c["ferro"])
    t.ret(x + meia - 2, y + 1, 2, base - y - 1, c["ferro2"])
    for i in range(x - meia + 3, x + meia - 2, 3):
        t.ret(i, y + 4, 1, 6, c["janela"])
        t.px(i, y + 3, c["ferro3"])


def mercado(t, x, base, c):
    torre(t, x + 36, base - 47, base, 5, c)
    torre(t, x + 98, base - 47, base, 5, c)
    for j in range(11):  # telhado central em dois níveis
        t.ret(x + 40 - j * 2, base - 34 + j, 54 + j * 4, 1, c["telha"] if j % 3 else c["telha2"])
    t.ret(x + 50, base - 40, 34, 6, c["ferro"])
    for i in range(x + 52, x + 83, 4):
        t.ret(i, base - 38, 2, 3, c["janela"])
    t.ret(x + 46, base - 42, 42, 2, c["ferro3"])
    t.ret(x + 8, base - 23, 118, 23, c["ferro"])
    t.ret(x + 8, base - 23, 118, 1, c["ferro3"])
    t.ret(x + 8, base - 9, 118, 1, c["ferro2"])
    for i in range(x + 20, x + 116, 8):  # janelas altas e porta em arco
        if x + 58 <= i <= x + 74:
            continue
        t.ret(i, base - 19, 4, 8, c["janela"])
        t.ret(i + 2, base - 19, 1, 8, c["ferro2"])
        t.px(i, base - 19, c["ferro"])
        t.px(i + 3, base - 19, c["ferro"])
        for k in (0, 2, 4):
            t.ret(i + k, base - 7, 1, 7, c["ferro2"])
    t.ret(x + 59, base - 18, 17, 18, c["ferro3"])
    t.ret(x + 61, base - 16, 13, 16, c["porta"])
    for dx in (61, 73):
        t.px(x + dx, base - 16, c["ferro3"])
    t.ret(x + 64, base - 8, 7, 8, c["janela"])
    t.ret(x + 67, base - 8, 1, 8, c["porta"])
    torre(t, x + 10, base - 58, base, 8, c)
    torre(t, x + 124, base - 58, base, 8, c)


def barco(t, x, y, c, cor):
    linhas = [
        "......TTTTTTTTTTTTTTTTT.......",
        "......tttttttttttttttt........",
        ".......C..J..J..J..J.C........",
        ".......C..J..J..J..J.C........",
        ".......CCCCCCCCCCCCCCC........",
        "H.....HCCCCCCCCCCCCCCC......HH",
        "HHHHHHHHHHHHHHHHHHHHHHHHHHHHH.",
        ".FFFFFFFFFFFFFFFFFFFFFFFFFFF..",
        "..HHHHHHHHHHHHHHHHHHHHHHHHH...",
        "...ssssssssssssssssssssss.....",
    ]
    t.sprite(x, y, linhas, dict(T=c["teto"], t=c["sombra"], C=cor, J=c["porta"], H=c["casco"], F=c["casco2"], s=c["sombra"]))


def cais(t, y, ate, c):
    t.ret(0, y, t.w, ate - y, c["pedra"])
    t.ret(0, y, t.w, 2, c["pedra3"])
    t.ret(0, y + 2, t.w, 1, c["pedra2"])
    for n, j in enumerate(range(y + 8, ate, 6)):
        t.ret(0, j, t.w, 1, c["junta"])
        for i in range((n % 2) * 11 + 3, t.w, 22):
            t.ret(i, j - 5 if j > y + 8 else y + 3, 1, 5, c["junta"])


PESSOA = [
    "......CCCCCC.............",
    "....CCCCCCCCCC...........",
    "...CCCCCCCCCCCC..........",
    "...CaaaCCCCCCCC..........",
    "...aaaaaCCCCCCCC.........",
    "...KKKaaCCCCCcCC.........",
    "..KKeKKaCCCCCcCC.........",
    "...KKKKaCCCCCcC..........",
    "...KKKKCCCCCcC...........",
    "....KcCCCCCcCC...........",
    "....CCCCCCCCCCC..........",
    "....CCCCcCCCCCCC.........",
    "...CCCCcCCCCCCCC.........",
    "...CCCCcCCCCCCCcC........",
    "..CCCCcCCCCCCCCcC........",
    ".KKCCcccCCCCCCCcC........",
    ".KKccccCCCCCCCcCC........",
    "..PPPPPPPPPPPPPP.........",
    ".PPPPPPPPPPPPPPPP........",
    ".PPPPPPpppppPPPPP........",
    ".PPPP....................",
    ".PPPp....................",
    ".PPPp....................",
    ".PPPp....................",
    ".PPPp....................",
    ".PPPp....................",
    "BBBBB....................",
    "BBBBB....................",
]


def pessoa(t, x, y, c):
    t.ret(x + 5, y + 20, 14, 8, c["caixote"])
    t.ret(x + 5, y + 20, 14, 1, c["caixote2"])
    t.ret(x + 5, y + 24, 14, 1, c["caixote2"])
    t.ret(x + 18, y + 20, 1, 8, c["caixote2"])
    t.sprite(x, y, PESSOA, dict(C=c["casaco"], c=c["casaco2"], K=c["pele"], a="#2b211f", e=c["ave"], P=c["calca"], p=c["calca2"], B=c["tenis"]))
    t.ret(x - 6, y + 16, 9, 1, c["note"])  # notebook no colo
    t.ret(x - 6, y + 17, 9, 1, c["note2"])
    for j in range(8):
        t.px(x - 7 - (7 - j) // 3, y + 9 + j, c["note2"])
        t.px(x - 6 - (7 - j) // 3, y + 9 + j, c["tela"])


def urubu(t, x, y, c, baixo=0):
    corpo = [
        "...AAAAAA...",
        "..AAAAAAAAA.",
        ".AAAAAaaAAAA",
        ".AAAAaaaaAAA",
        "..AAAAaaaAAa",
        "...AAAAAA.aa",
        "....g..g....",
        "....g..g....",
        "...gg.gg....",
    ]
    cores = dict(A=c["ave"], a=c["ave2"], g=c["ave3"])
    t.sprite(x, y + 5, corpo, cores)
    t.sprite(x - 3, y + baixo, ["..ggg.", "gggAg.", "g..ggg", "....gg", "....AA"], cores)


def mangueira(t, x, y, c, r):
    t.ret(x + 14, y + 26, 6, 40, c["tronco"])
    t.ret(x + 10, y + 30, 5, 3, c["tronco"])
    copas = [(16, 10, 14), (4, 18, 12), (28, 16, 13), (15, 24, 13)]
    for dx, dy, raio in copas:
        t.disco(x + dx, y + dy, raio, c["folha2"])
    for dx, dy, raio in copas:
        t.disco(x + dx - 1, y + dy - 2, raio - 2, c["folha"])
    for _ in range(46):
        dx, dy, raio = r.choice(copas)
        i, j = x + dx + r.randint(-raio + 4, raio - 5), y + dy + r.randint(-raio + 3, raio - 6)
        t.ret(i, j, 3, 1, c["folha3"])
        t.px(i + 1, j + 1, c["folha3"])
    for i, j in ((2, 27), (12, 35), (24, 27), (17, 15)):
        t.ret(x + i, y + j, 2, 3, c["manga"])


def poste(t, x, y, base, c):
    t.ret(x, y + 7, 2, base - y - 7, c["poste"])
    t.ret(x - 1, base - 3, 4, 3, c["poste"])
    t.ret(x - 3, y, 8, 1, c["poste"])
    t.ret(x - 1, y - 2, 4, 2, c["poste"])
    t.ret(x - 2, y + 1, 6, 5, c["luz"])
    t.ret(x - 2, y + 6, 6, 1, c["poste"])


# ---------------------------------------------------------------- montagem
def documento(w, h, titulo, css, corpo):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 4}" height="{h * 4}" '
        f'role="img" shape-rendering="crispEdges"><title>{titulo}</title><style>{css}'
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.capa{display:none}}"
        f"</style>{corpo}</svg>\n"
    )


def dialogo(c, w, y, h):
    """Caixa de diálogo: uma capa da cor do fundo anda aos saltos e revela letra por letra."""
    t, css, corpo = Tela(w, y + h), [], []
    t.ret(4, y + 1, w - 8, h - 5, c["borda"])
    t.ret(3, y + 2, w - 6, h - 7, c["borda"])
    t.ret(5, y + 3, w - 10, h - 9, c["caixa"])
    lw = int(largura(NOME))
    t.ret(12, y - 6, lw + 12, 15, c["nome_fundo"])
    t.ret(11, y - 5, lw + 14, 13, c["nome_fundo"])
    corpo += [t.svg(), escrever(NOME, 18, y + 5, c["nome"])]
    total = SEGUNDOS_POR_FALA * len(FALAS)
    pct = lambda s: f"{100 * s / total:.2f}%"
    corpo.append(f'<clipPath id="dentro"><path d="M5 {y + 9}h{w - 10}v{h - 15}h-{w - 10}z"/></clipPath><g clip-path="url(#dentro)">')
    for k, linhas in enumerate(FALAS):
        ini, fim = k * SEGUNDOS_POR_FALA, (k + 1) * SEGUNDOS_POR_FALA
        css.append(
            f"@keyframes f{k}{{0%{{opacity:{int(k == 0)}}}{pct(ini)}{{opacity:1}}{pct(fim)}{{opacity:0}}100%{{opacity:0}}}}"
            f".f{k}{{opacity:{int(k == 0)};animation:f{k} {total}s step-end infinite}}"
        )
        corpo.append(f'<g class="f{k}">')
        agora = ini + 0.4
        for n, linha in enumerate(linhas):
            base = y + 23 + n * 16
            assert largura(linha) <= w - 28, f"fala comprida demais: {linha}"
            quadros, dx = ["0%{transform:none}"], 0
            for a in avancos(linha):
                dx += a
                agora += SEGUNDOS_POR_LETRA
                quadros.append(f"{pct(agora)}{{transform:translateX({dx:g}px)}}")
            quadros.append(f"{pct(agora + 0.05)},100%{{transform:translateX({w}px)}}")
            css.append(f"@keyframes l{k}{n}{{{''.join(quadros)}}}.l{k}{n}{{animation:l{k}{n} {total}s step-end infinite}}")
            corpo.append(escrever(linha, 13, base, c["texto"]))
            corpo.append(f'<path class="capa l{k}{n}" fill="{c["caixa"]}" d="M12 {base - 13}h{w - 20}v17h-{w - 20}z"/>')
        corpo.append("</g>")
    corpo.append("</g>")
    s = Tela(w, y + h)
    for j in range(4):
        s.ret(w - 21 + j, y + h - 14 + j, 7 - 2 * j, 1, c["borda"])
    css.append("@keyframes seta{50%{transform:translateY(-2px)}}.seta{animation:seta 1s step-end infinite}")
    corpo.append(f'<g class="seta">{s.svg()}</g>')
    return "".join(css), "".join(corpo)


def abertura(c, titulo):
    W, H, HORIZONTE, CAIS, CAIXA = 320, 176, 82, 98, 124
    r, corpo, css = Random(7), [], []
    grupo = lambda tela, classe="": corpo.append(f'<g class="{classe}">{tela.svg()}</g>' if classe else tela.svg())

    fundo = Tela(W, H)
    ceu(fundo, c, HORIZONTE)
    if c["estrelas"]:
        fundo.disco(206, 24, 10, c["astro"])
        for i, j, q in ((202, 20, 3), (209, 28, 2), (208, 18, 1)):
            fundo.disco(i, j, q, "#d9c999")
        nuvem(fundo, 214, 40, 48, c)
        nuvem(fundo, 160, 58, 36, c)
    else:
        fundo.disco(196, 66, 9, c["astro"])
        for i, j, w in ((-10, 8, 92), (70, 14, 70), (150, 7, 96), (226, 16, 100), (168, 27, 54), (20, 27, 44)):
            nuvem(fundo, i, j, w, c)
        nuvem(fundo, 214, 62, 40, c)
    x = 140
    while x < W:  # mata da Ilha das Onças, do outro lado da baía
        w = r.randint(4, 9)
        fundo.ret(x, HORIZONTE - r.randint(2, 5), w, 6, c["ilha"])
        x += w
    fundo.ret(0, HORIZONTE, W, CAIS - HORIZONTE, c["rio"])
    grupo(fundo)

    if c["estrelas"]:
        for k in range(2):
            e = Tela(W, H)
            for _ in range(20):
                i, j = r.randint(4, 316), r.randint(3, 52)
                if (i - 206) ** 2 + (j - 24) ** 2 > 200:
                    e.px(i, j, c["texto"])
            grupo(e, f"e{k}")
        css.append("@keyframes pisca{45%{opacity:.25}60%{opacity:1}}.e0{animation:pisca 5s step-end infinite}.e1{animation:pisca 7s 2s step-end infinite}")

    for k in range(2):  # dois quadros de água alternando
        a = Tela(W, H)
        for j in range(HORIZONTE + 1, CAIS, 2):
            for _ in range(9):
                a.ret(r.randint(146, 316), j + r.randint(0, 1), r.randint(3, 12), 1, r.choice([c["rio2"], c["rio2"], c["brilho"]]))
            cx = 206 if c["estrelas"] else 196
            a.ret(cx - r.randint(2, 7), j, r.randint(5, 11), 1, c["reflexo"])
        grupo(a, f"a{k}")
    css.append("@keyframes troca{50%{opacity:0}}.a0{animation:troca 1.8s step-end infinite}.a1{animation:troca 1.8s -.9s step-end infinite}")

    b1, b2 = Tela(W, H), Tela(W, H)
    barco(b2, 280, 78, c, c["casco2"])
    barco(b1, 158, 84, c, c["cabine"])
    grupo(b2, "b2")
    grupo(b1, "b1")
    css.append("@keyframes boia{50%{transform:translateY(1px)}}.b1{animation:boia 2.6s step-end infinite}.b2{animation:boia 3.4s -1s step-end infinite}")

    frente = Tela(W, H)
    mercado(frente, 8, CAIS, c)
    cais(frente, CAIS, H, c)
    frente.ret(194, CAIS - 5, 5, 8, c["poste"])  # cabeço de amarração
    frente.ret(193, CAIS - 6, 7, 2, c["poste"])
    mangueira(frente, 288, 42, c, r)
    poste(frente, 274, 56, 115, c)
    if c["estrelas"]:
        frente.ret(247, 113, 22, 1, c["guarda2"])  # guarda-chuva fechado no chão
        frente.ret(249, 112, 15, 2, c["guarda"])
        frente.ret(268, 111, 1, 2, c["guarda2"])
    if c["chuva"]:
        for j in range(9):  # guarda-chuva aberto
            m = round(19 * (1 - (1 - (j + 1) / 9) ** 2) ** 0.5)
            frente.ret(246 - m, 71 + j, 2 * m, 1, c["guarda"])
            frente.ret(246 + m // 3, 71 + j, m - m // 3, 1, c["guarda2"])
        for i in range(228, 264, 9):
            frente.ret(i, 80, 7, 1, c["guarda"] if i < 250 else c["guarda2"])
        frente.ret(246, 68, 1, 3, c["poste"])
        frente.ret(246, 80, 1, 24, c["poste"])
    pessoa(frente, 234, 87, c)
    grupo(frente)

    codigo = Tela(W, H)
    codigo.px(225, 98, c["casaco2"])
    codigo.px(226, 100, c["casaco2"])
    grupo(codigo, "a0")

    for k in range(2):
        u = Tela(W, H)
        urubu(u, 190, CAIS - 20, c, k)
        grupo(u, f"u{k}")
    css.append("@keyframes u0{70%{opacity:0}78%{opacity:1}84%{opacity:0}92%{opacity:1}}@keyframes u1{0%{opacity:0}70%{opacity:1}78%{opacity:0}84%{opacity:1}92%{opacity:0}}"
               ".u0{animation:u0 6s step-end infinite}.u1{opacity:0;animation:u1 6s step-end infinite}")

    if c["halo_op"] != "0":
        l = Tela(W, H)
        for y in range(H):
            for x in range(W):
                d = ((x - 274.5) ** 2 + (y - 59) ** 2) ** 0.5
                if d < 13 or (d < 21 and (x + y) % 2) or (d < 29 and x % 4 == (y % 2) * 2 and y % 2 == 0):
                    l.px(x, y, c["halo"])
                if ((x - 274.5) / 30) ** 2 + ((y - 113) / 5) ** 2 < 1:
                    l.px(x, y, c["halo"])
        corpo.append(f'<g class="lampada" opacity="{c["halo_op"]}">{l.svg()}</g>')
        css.append("@keyframes falha{91%{opacity:.05}92%{opacity:.16}94%{opacity:.07}95%{opacity:.16}}.lampada{animation:falha 9s step-end infinite}")

    if c["chuva"]:
        for k, (dur, n) in enumerate(((0.9, 46), (1.3, 34))):
            alt = CAIXA
            gotas = []
            for _ in range(n):
                i, j, q = r.randint(0, W + 30), r.randint(0, alt - 1), 4 - k
                for dy in (0, -alt):
                    gotas.append(f"M{i} {j + dy}h1v{q}h-1zM{i - 1} {j + dy + q}h1v{q}h-1z")
            corpo.append(f'<path class="c{k}" fill="{c["chuva"]}" fill-opacity="{0.75 - 0.25 * k}" d="{"".join(gotas)}"/>')
            css.append(f".c{k}{{animation:chuva {dur}s steps({28 - 6 * k}) infinite}}")
        css.append(f"@keyframes chuva{{to{{transform:translate(-31px,{CAIXA}px)}}}}")

    base = Tela(W, H)
    base.ret(0, CAIXA - 1, W, H - CAIXA + 1, c["junta"])
    grupo(base)
    css_caixa, svg_caixa = dialogo(c, W, CAIXA, H - CAIXA)
    return documento(W, H, titulo, "".join(css) + css_caixa, "".join(corpo) + svg_caixa)


# ---------------------------------------------------------------- vinhetas dos projetos
COSTAS = [
    "....CCCCC....",
    "..CCCCCCCCC..",
    ".CCCCCCCCCCC.",
    ".CCCCCcCCCCC.",
    ".CCCCCcCCCCC.",
    ".CCCCCcCCCCC.",
    "..CCCCcCCCC..",
    "...CCCCCCC...",
    "..CcccccccC..",
    ".CCCCCCCCCCC.",
    "CCCCCCCCCCCCC",
    "CCcCCCCCCCcCC",
    "CCcCCCCCCCcCC",
    "CCcCCCCCCCcCC",
    "CCcCCCCCCCcCC",
    "KK.CCCCCCC.KK",
    "...PPPPPPP...",
    "...PPPpPPP...",
    "...PPPpPPP...",
    "...PPP.PPP...",
    "...PPP.PPP...",
    "...PPP.PPP...",
    "..BBBB.BBBB..",
]


def vinheta_jogo(c):
    """Duas portas, uma seta que não se decide."""
    W, H, CHAO = 320, 96, 74
    t = Tela(W, H)
    t.ret(0, 0, W, CHAO, c["pedra2"])
    for n, y in enumerate(range(0, CHAO, 9)):
        t.ret(0, y, W, 1, c["junta"])
        for x in range((n % 2) * 13, W, 26):
            t.ret(x, y, 1, 9, c["junta"])
    t.ret(0, CHAO, W, H - CHAO, c["pedra"])
    t.ret(0, CHAO, W, 2, c["pedra3"])
    for x in range(-40, W, 32):
        for y in range(CHAO + 2, H):
            t.px(x + (y - CHAO) * (1 if x < W // 2 else -1) + 20, y, c["pedra2"])
    luzes = [Tela(W, H), Tela(W, H)]
    portas = ((84, c["janela"], c["guarda2"]), (210, c["tela"], c["cabine"]))
    for k, (x, clara, media) in enumerate(portas):
        for j in range(8):
            m = round(16 * (1 - (1 - (j + 1) / 8) ** 2) ** 0.5)
            t.ret(x + 13 - m, 22 + j, 2 * m, 1, c["pedra3"])
        t.ret(x - 3, 30, 32, CHAO - 30, c["pedra3"])
        for y in range(26, CHAO):
            m = 13 if y > 31 else 13 - (32 - y)
            t.ret(x + 13 - m, y, 2 * m, 1, c["porta"])
            luzes[k].ret(x + 13 - m, y, 2 * m, 1, clara if (y + 1) % 4 else media)
        for y in range(CHAO, H):
            q = (y - CHAO) // 2
            for i in range(x - q, x + 26 + q):
                if (i + y) % 2:
                    luzes[k].px(i, y, clara)
        s = Tela(W, H)
        for j in range(5):
            s.ret(x + 8 + j, 11 + j, 10 - 2 * j, 1, clara if c["estrelas"] else c["borda"])
        luzes[k].p.update(s.p)
    pes = Tela(W, H)
    pes.ret(153, 90, 14, 2, c["junta"])
    pes.sprite(153, 68, COSTAS, dict(C=c["casaco"], c=c["casaco2"], K=c["pele"], P=c["calca"], p=c["calca2"], B=c["tenis"]))
    css = "@keyframes d{50%{opacity:0}}.d0{animation:d 3.2s step-end infinite}.d1{animation:d 3.2s -1.6s step-end infinite}@media (prefers-reduced-motion:reduce){.d1{opacity:0}}"
    corpo = t.svg() + f'<g class="d0">{luzes[0].svg()}</g><g class="d1">{luzes[1].svg()}</g>' + pes.svg()
    return documento(W, H, "Pixel art: alguém parado diante de duas portas, com a seta de escolha pulando entre elas.", css, corpo)


def vinheta_assistente(c):
    """Um robô lê o código linha por linha e aponta uma delas."""
    W, H = 320, 96
    r, t = Random(11), Tela(W, H)
    t.ret(28, 6, 168, 72, c["note2"])
    t.ret(30, 8, 164, 66, c["caixa"])
    t.ret(98, 78, 28, 3, c["note2"])
    t.ret(84, 81, 56, 2, c["note"])
    recuos, tons = [0, 1, 1, 2, 2, 1, 0, 1], [c["media"], c["alta"], c["alta"], c["baixa"], c["note2"]]
    for n, rec in enumerate(recuos):
        y, x = 13 + n * 7, 44 + rec * 10
        t.ret(35, y, 3, 3, c["grade"] if c["estrelas"] else c["note"])
        for _ in range(r.randint(2, 4)):
            w = r.randint(8, 24)
            if x + w < 182:
                t.ret(x, y, w, 3, r.choice(tons))
            x += w + 4
    fundo = Tela(W, H)
    fundo.ret(0, 0, W, 82, "#112c45" if c["estrelas"] else "#9fc4c3")
    fundo.ret(0, 82, W, 14, c["caixote"])
    fundo.ret(0, 82, W, 2, c["caixote2"])
    robo = Tela(W, H)
    robo.ret(252, 14, 2, 8, c["note2"])
    robo.ret(251, 11, 4, 4, c["baixa"])
    robo.ret(234, 22, 38, 27, c["note"])
    robo.ret(233, 24, 40, 23, c["note"])
    robo.ret(234, 47, 38, 2, c["note2"])
    robo.ret(237, 27, 28, 15, c["porta"])
    robo.ret(246, 49, 14, 3, c["note2"])
    robo.ret(238, 52, 30, 24, c["note"])
    robo.ret(238, 74, 30, 2, c["note2"])
    robo.ret(243, 57, 12, 8, c["casaco"])
    robo.ret(245, 59, 8, 1, c["tela"])
    robo.ret(245, 62, 5, 1, c["tela"])
    robo.ret(268, 54, 5, 14, c["note2"])
    robo.ret(224, 55, 14, 4, c["note2"])
    robo.ret(220, 53, 5, 6, c["note"])
    robo.ret(241, 76, 8, 6, c["note2"])
    robo.ret(257, 76, 8, 6, c["note2"])
    olhos, piscada = Tela(W, H), Tela(W, H)
    for x in (241, 252):
        olhos.ret(x, 30, 5, 7, c["tela"])
        piscada.ret(x, 34, 5, 1, c["tela"])
    leitura, achado = Tela(W, H), Tela(W, H)
    leitura.ret(30, 11, 164, 1, c["alta"])
    leitura.ret(30, 17, 164, 1, c["alta"])
    y = 13 + 4 * 7
    for x in range(64, 130):
        achado.px(x, y + 4 + (x // 2) % 2, c["guarda"])
    achado.ret(200, 34, 18, 13, c["guarda"])
    achado.ret(218, 45, 3, 4, c["guarda"])
    achado.ret(208, 36, 2, 6, c["ave"])
    achado.ret(208, 44, 2, 2, c["ave"])
    passos = "".join(f"{n * 9}%{{transform:translateY({n * 7}px)}}" for n in range(8))
    css = (f"@keyframes le{{{passos}72%,100%{{transform:translateY(28px)}}}}.le{{animation:le 6s step-end infinite}}"
           "@keyframes viu{0%{opacity:0}72%,100%{opacity:1}}.viu{animation:viu 6s step-end infinite}"
           "@keyframes ab{40%{opacity:0}43%{opacity:1}}@keyframes fe{0%{opacity:0}40%{opacity:1}43%{opacity:0}}"
           ".ab{animation:ab 4s step-end infinite}.fe{opacity:0;animation:fe 4s step-end infinite}"
           "@media (prefers-reduced-motion:reduce){.le{transform:translateY(28px)}}")
    corpo = (fundo.svg() + '<g transform="translate(12 0)">' + t.svg() + f'<g class="le">{leitura.svg()}</g>' + robo.svg() + f'<g class="ab">{olhos.svg()}</g>'
             f'<g class="fe">{piscada.svg()}</g><g class="viu">{achado.svg()}</g></g>')
    return documento(W, H, "Pixel art: um robô lê código linha por linha e sublinha um trecho.", css, corpo)


def vinheta_mercado(c):
    """Candles que sobem da baía, com um urubu pousado no topo."""
    W, H, AGUA = 320, 96, 82
    r, t = Random(26), Tela(W, H)
    ceu(t, c, AGUA)
    t.ret(0, AGUA, W, H - AGUA, c["rio"])
    for y in range(AGUA + 1, H, 2):
        for _ in range(14):
            t.ret(r.randint(-4, W), y, r.randint(4, 14), 1, r.choice([c["rio2"], c["rio2"], c["brilho"]]))
    corpo, css = [], []
    precos = [74, 66, 70, 60, 50, 56, 63, 53, 43, 49, 39, 45, 54, 47, 36, 28, 35, 43, 33, 24, 31, 38, 32]  # valores inventados
    velas, fechos = list(zip(precos, precos[1:])), precos[1:]
    topo = min(range(22), key=lambda k: min(velas[k]))
    for k, (a, f) in enumerate(velas):
        v, x = Tela(W, H), 20 + k * 13
        cor = c["alta"] if f < a else c["baixa"]
        y, h = min(a, f), max(2, abs(a - f))
        pavio = 0 if k == topo else r.randint(2, 5)
        v.ret(x + 3, y - pavio, 1, h + pavio + r.randint(2, 6), cor)
        v.ret(x, y, 7, h, cor)
        corpo.append(f'<g class="v" style="animation-delay:{k * 0.12 - 10:.2f}s">{v.svg()}</g>')
    m, ant = Tela(W, H), None
    for x in range(23 + 4 * 13, 23 + 21 * 13 + 1):  # média móvel de 5
        pos = (x - 23) / 13
        k = min(int(pos), 20)
        media = lambda i: sum(fechos[max(0, i - 4):i + 1]) / len(fechos[max(0, i - 4):i + 1])
        y = round(media(k) + (media(k + 1) - media(k)) * (pos - k))
        m.ret(x, min(y, ant or y), 1, abs(y - (ant or y)) + 2, c["media"])
        ant = y
    for q in range(2):
        u = Tela(W, H)
        urubu(u, 20 + topo * 13 - 3, min(velas[topo]) - 14, c, q)
        corpo.append(f'<g class="u{q}">{u.svg()}</g>')
    css.append("@keyframes v{0%{opacity:0}4%{opacity:1}}.v{animation:v 10s step-end infinite}"
               "@keyframes u0{70%{opacity:0}78%{opacity:1}}@keyframes u1{0%{opacity:0}70%{opacity:1}78%{opacity:0}}"
               ".u0{animation:u0 5s step-end infinite}.u1{opacity:0;animation:u1 5s step-end infinite}")
    return documento(W, H, "Pixel art: gráfico de candles sobre a baía, com média móvel e um urubu pousado no topo.",
                     "".join(css), t.svg() + "".join(corpo[:22]) + m.svg() + "".join(corpo[22:]))


def botao(texto):
    w, h = int(largura(texto)) + 25, 25
    t = Tela(w, h)
    t.ret(1, 2, w - 2, h - 2, "#083f38")
    t.ret(0, 3, w, h - 4, "#083f38")
    t.ret(1, 0, w - 2, h - 4, "#0f7466")
    t.ret(0, 1, w, h - 6, "#0f7466")
    t.ret(2, 1, w - 4, 1, "#37b79f")
    return documento(w, h, texto, "", t.svg() + escrever(texto, 13, 15, "#fbfdf9")).replace(
        f'width="{w * 4}" height="{h * 4}"', f'width="{w * 2}" height="{h * 2}"')


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    cena = "Pixel art animada: uma pessoa programa no cais do Ver-o-Peso, em Belém, "
    for nome, c, hora in (("noite", NOITE, "à noite."), ("tarde", TARDE, "na chuva da tarde.")):
        arquivos = {
            "abertura": abertura(c, cena + hora),
            "jogo": vinheta_jogo(c),
            "assistente": vinheta_assistente(c),
            "mercado": vinheta_mercado(c),
        }
        for peca, svg in arquivos.items():
            (SAIDA / f"{peca}-{nome}.svg").write_text(svg, encoding="utf-8")
    (SAIDA / "botao-linkedin.svg").write_text(botao("LinkedIn"), encoding="utf-8")
    (SAIDA / "botao-email.svg").write_text(botao("Mandar e-mail"), encoding="utf-8")
