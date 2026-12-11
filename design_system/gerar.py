#!/usr/bin/env python3
"""Gerador de carrosseis do Bit a Bit (@sigabitabit).

Uso:
    python3 gerar.py roteiro.json pasta-de-saida/

O roteiro.json descreve as telas. Veja exemplo/roteiro.json e o guia
(DESIGN-SYSTEM.md) para os tipos de tela e os campos de cada um.

Marcacao dentro dos textos:
    *palavra*   destaque em verde neon
    [palavra]   palavra dentro de um bloco ciano (o "bit marcado")
    \n          quebra de linha forcada

Regras fixas da marca (nao ha opcao para mudar):
    sem linhas ou tracos decorativos, sem setas de "arraste",
    sem numeracao de pagina (1/6, 2/6...).
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = os.path.join(AQUI, "fontes")

# ---------------------------------------------------------------- tokens
W, H = 1080, 1350
MARGEM = 96            # lateral, topo e base
LARG = W - 2 * MARGEM  # 888 de area util
TOPO = 112
BASE_RODAPE = H - MARGEM          # linha de base do rodape (1254)
LIMITE_CONTEUDO = H - 200         # nada de texto abaixo disso (1150)

COR = {
    "noite": (10, 16, 34),       # #0A1022 fundo
    "noite2": (18, 27, 53),      # #121B35 superficie
    "gelo": (238, 243, 255),     # #EEF3FF texto principal
    "nevoa": (141, 155, 191),    # #8D9BBF texto de apoio
    "ciano": (0, 229, 255),      # #00E5FF
    "menta": (30, 242, 196),     # #1EF2C4
    "neon": (61, 255, 136),      # #3DFF88
    "teal": (17, 120, 104),      # #117868 (so no logo/blocos)
    "musgo": (31, 122, 77),      # #1F7A4D (so no logo/blocos)
}


def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(FONTES, nome + ".ttf"), int(tam))


F_TITULO = "BricolageGrotesque-800"
F_TITULO2 = "BricolageGrotesque-700"
F_CORPO = "Inter-400"
F_CORPO_MED = "Inter-500"
F_MONO = "JetBrainsMono-500"
F_MONO_B = "JetBrainsMono-700"


# ---------------------------------------------------------------- texto rico
def parse(texto):
    """Devolve linhas forcadas -> palavras -> segmentos (texto, estilo)."""
    linhas = []
    for bruta in str(texto).split("\n"):
        palavras, atual, seg, estilo = [], [], "", "n"

        def fecha_seg():
            nonlocal seg
            if seg:
                atual.append((seg, estilo))
                seg = ""

        for ch in bruta:
            if ch == "*":
                fecha_seg()
                estilo = "n" if estilo == "d" else "d"
            elif ch == "[":
                fecha_seg()
                estilo = "b"
            elif ch == "]":
                fecha_seg()
                estilo = "n"
            elif ch == " ":
                fecha_seg()
                if atual:
                    palavras.append((atual, estilo))
                atual = []
            else:
                seg += ch
        fecha_seg()
        if atual:
            palavras.append((atual, estilo))
        linhas.append([p for p, _ in palavras])
    return linhas


PAD_BLOCO = 0.16  # folga do bloco ciano, em fracao do tamanho da fonte


def larg_seg(f, txt, est, tam):
    w = f.getlength(txt)
    if est == "b":
        w += 2 * PAD_BLOCO * tam
    return w


def larg_palavra(f, palavra, tam):
    return sum(larg_seg(f, t, e, tam) for t, e in palavra)


def quebra(texto, f, tam, largura):
    esp = f.getlength(" ")
    saida = []
    for linha in parse(texto):
        cur, w = [], 0
        for p in linha:
            pw = larg_palavra(f, p, tam)
            if cur and w + esp + pw > largura:
                saida.append(cur)
                cur, w = [p], pw
            else:
                w = pw if not cur else w + esp + pw
                cur.append(p)
        saida.append(cur)
    return saida


def desenha_texto(d, x, y, texto, nome_fonte, tam, cor, largura=LARG,
                  entre=1.3, cor_destaque=None, cor_bloco=None,
                  cor_texto_bloco=None, medir=False):
    """Desenha texto rico com quebra. Devolve a altura usada."""
    f = fonte(nome_fonte, tam)
    cor_destaque = cor_destaque or COR["neon"]
    cor_bloco = cor_bloco or COR["ciano"]
    cor_texto_bloco = cor_texto_bloco or COR["noite"]
    linhas = quebra(texto, f, tam, largura)
    passo = tam * entre
    asc, desc = f.getmetrics()
    esp = f.getlength(" ")
    if not medir:
        pad = PAD_BLOCO * tam
        for i, linha in enumerate(linhas):
            ly = y + i * passo
            segs = []  # (texto, estilo, comeca_palavra)
            for palavra in linha:
                for k, (txt, est) in enumerate(palavra):
                    segs.append((txt, est, k == 0))
            cx = x
            pecas, runs = [], []
            for n, (txt, est, novo) in enumerate(segs):
                ant = segs[n - 1][1] if n else None
                prox = segs[n + 1][1] if n + 1 < len(segs) else None
                if novo and n:
                    cx += esp
                if est == "b" and ant != "b":
                    runs.append([cx, None])
                    cx += pad
                pecas.append((cx, txt, est))
                cx += f.getlength(txt)
                if est == "b" and prox != "b":
                    cx += pad
                    runs[-1][1] = cx
            for x0, x1 in runs:
                d.rounded_rectangle([x0, ly + asc * 0.16, x1, ly + asc + desc * 0.5],
                                    radius=int(tam * 0.12), fill=cor_bloco)
            for px, txt, est in pecas:
                c = cor_texto_bloco if est == "b" else (cor_destaque if est == "d" else cor)
                d.text((px, ly), txt, font=f, fill=c)
    return (len(linhas) - 1) * passo + tam * 1.12


def cabe(texto, nome_fonte, tams, largura, altura, entre, max_linhas=None):
    """Escolhe o maior tamanho que cabe na caixa."""
    for t in tams:
        f = fonte(nome_fonte, t)
        n = len(quebra(texto, f, t, largura))
        h = (n - 1) * t * entre + t * 1.12
        if h <= altura and (max_linhas is None or n <= max_linhas):
            return t
    return None


# ---------------------------------------------------------------- pecas
def blocos_logo(d, x, y, lado, mono=None):
    """Logo de degraus (6 blocos), canto inferior esquerdo em (x, y+3*lado)."""
    g = lado * 0.22
    p = lado + g
    cores = {
        (0, 2): "ciano", (1, 2): "teal", (2, 2): "musgo",
        (1, 1): "menta", (2, 1): "musgo", (2, 0): "neon",
    }
    for (cx, cy), nome in cores.items():
        bx, by = x + cx * p, y + cy * p
        d.rounded_rectangle([bx, by, bx + lado, by + lado],
                            radius=max(2, int(lado * 0.12)),
                            fill=mono or COR[nome])
    return 3 * lado + 2 * g


def rodape(d, cfg, cor_texto=None, mono=None, fonte_txt=None, sem_logo=False):
    """Logo pequeno + @. cfg["rodape"] = "direita" (padrao) ou "esquerda".
    A linha de base do texto fica na mesma linha da base do logo."""
    lado = 19
    tam_logo = 3 * lado + 2 * lado * 0.22
    y0 = BASE_RODAPE - tam_logo
    f = fonte(F_MONO, 28)
    cor_texto = cor_texto or COR["nevoa"]
    asc, desc = f.getmetrics()
    handle = cfg["handle"]
    direita = cfg.get("rodape", "direita") == "direita"
    if sem_logo:
        tam_logo, extra = 0, 0
    else:
        extra = 22
    if direita:
        xl = W - MARGEM - tam_logo
        if not sem_logo:
            blocos_logo(d, xl, y0, lado, mono=mono)
        d.text((xl - extra, BASE_RODAPE), handle, font=f, fill=cor_texto, anchor="rs")
    else:
        if not sem_logo:
            blocos_logo(d, MARGEM, y0, lado, mono=mono)
        d.text((MARGEM + tam_logo + extra, BASE_RODAPE), handle, font=f,
               fill=cor_texto, anchor="ls")
    if fonte_txt:
        ff = fonte(F_MONO, 22)
        txt = "Fonte: " + fonte_txt
        a2, d2 = ff.getmetrics()
        fx = MARGEM if direita else W - MARGEM - ff.getlength(txt)
        d.text((fx, BASE_RODAPE), txt, font=ff, fill=cor_texto, anchor="ls")


def etiqueta(d, y, texto, cor=None, cor_bit=None):
    """Etiqueta de editoria: um bit (quadradinho) + texto mono em caixa alta."""
    f = fonte(F_MONO_B, 28)
    asc, desc = f.getmetrics()
    lado = 18
    cy = y + asc * 0.62
    d.rounded_rectangle([MARGEM, cy - lado / 2, MARGEM + lado, cy + lado / 2],
                        radius=3, fill=cor_bit or COR["ciano"])
    d.text((MARGEM + lado + 16, y), texto.upper(), font=f,
           fill=cor or COR["ciano"])
    return asc + desc


def degraus_grandes(d, canto="sup-dir", lado=150, cores=None):
    """Escada de blocos grande, cortada pela borda. So capa e fechamento."""
    g = int(lado * 0.16)
    p = lado + g
    cores = cores or ["ciano", "menta", "neon"]
    if canto == "sup-dir":
        # 3 degraus descendo da direita para a esquerda, presos no topo
        x_dir = W + int(lado * 0.35)
        for col in range(3):
            altura = 3 - col
            x = x_dir - (col + 1) * p
            for row in range(altura):
                y = -int(lado * 0.4) + row * p
                nome = cores[min(2, 2 - col)] if row == altura - 1 else (
                    "teal" if col == 1 else "musgo")
                d.rounded_rectangle([x, y, x + lado, y + lado],
                                    radius=int(lado * 0.12), fill=COR[nome])
    else:  # inf-dir, subindo como o logo
        x_dir = W + int(lado * 0.35)
        y_base = H - 260
        for col in range(3):
            altura = 3 - col
            x = x_dir - (col + 1) * p
            for row in range(altura):
                y = y_base - (row + 1) * p
                topo = row == altura - 1
                nome = cores[2 - col] if topo else ("musgo" if col == 0 else "teal")
                d.rounded_rectangle([x, y, x + lado, y + lado],
                                    radius=int(lado * 0.12), fill=COR[nome])


def abre_imagem(caminho, w, h, foco=0.5):
    """Recorte 'cover' com ponto de foco vertical (0=topo, 1=base)."""
    im = Image.open(caminho).convert("RGB")
    esc = max(w / im.width, h / im.height)
    nw, nh = int(im.width * esc + 0.5), int(im.height * esc + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = int((nh - h) * float(foco))
    return im.crop((x, y, x + w, y + h))


def placeholder(w, h):
    """Area marcada de onde a foto entra (quando ainda nao ha foto)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx / w * 0.4 + yy / h * 0.6)[..., None]
    a = np.array((30, 46, 84), np.float32)
    b = np.array(COR["noite2"], np.float32)
    im = Image.fromarray((a * (1 - t) + b * t).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(im)
    f = fonte(F_MONO_B, 30)
    txt = "FOTO AQUI"
    tw = f.getlength(txt)
    lado = 26
    x0 = (w - tw - lado - 18) / 2
    cy = h * 0.42
    d.rounded_rectangle([x0, cy - lado / 2, x0 + lado, cy + lado / 2], radius=4,
                        fill=COR["ciano"])
    d.text((x0 + lado + 18, cy - 21), txt, font=f, fill=COR["gelo"])
    return im


def imagem_ou_placeholder(tela, base, w, h):
    cam = tela.get("imagem")
    if cam and cam != "PLACEHOLDER":
        cam = cam if os.path.isabs(cam) else os.path.join(base, cam)
        if os.path.exists(cam):
            return abre_imagem(cam, w, h, tela.get("foco", 0.5)), True
        print(f"  aviso: imagem nao encontrada: {cam} (usei o espaco marcado)")
    return placeholder(w, h), False


def mascara_degraus(w, h, degrau, raio, sangra=False, desloc=0):
    """Mascara da foto com o canto superior direito cortado em escadinha,
    os mesmos 3 degraus do logo. sangra=True quando a foto encosta nas bordas
    da tela (capa): ai so os cantos internos dos degraus sao arredondados."""
    k = 4  # desenha em 4x e reduz, para a borda sair lisa
    W4, H4, s4, r4 = w * k, h * k, degrau * k, raio * k
    m = Image.new("L", (W4, H4), 0)
    md = ImageDraw.Draw(m)
    ext = r4 * 2 if sangra else 0  # empurra os cantos de fora para fora da tela
    # faixa de cada degrau: linha i (0 = topo) vai ate W - (3 - i) * degrau
    d4 = desloc * k
    for i in range(3):
        x1 = W4 - d4 - (3 - i) * s4
        md.rounded_rectangle([-ext, d4 + i * s4 - (ext + d4 if i == 0 else 0), x1, H4 + r4 * 2],
                             radius=r4, fill=255)
    md.rounded_rectangle([-ext, d4 + 3 * s4, W4 + ext, H4 + (ext or 0)], radius=r4, fill=255)
    if not sangra:
        # base e lado esquerdo com cantos arredondados normais
        corte = Image.new("L", (W4, H4), 0)
        ImageDraw.Draw(corte).rounded_rectangle([0, 0, W4 - 1, H4 - 1], radius=r4, fill=255)
        from PIL import ImageChops
        m = ImageChops.multiply(m, Image.eval(corte, lambda v: v))
        # o canto superior esquerdo da primeira faixa ja vem arredondado
    return m.resize((w, h), Image.LANCZOS)


def blocos_canto(d, x_dir, y_topo, degrau, gap):
    """Os 6 quadradinhos do logo, girados 90 graus no sentido anti-horario,
    encaixados no recorte em degraus do canto superior direito da foto.
    (x_dir, y_topo) = canto superior direito da area de 3 x 3 degraus."""
    lado = degrau - gap
    x0 = x_dir - 3 * degrau
    # (coluna, linha) a partir do canto superior esquerdo da area 3 x 3
    cores = {(2, 2): "ciano", (2, 1): "teal", (2, 0): "musgo",
             (1, 1): "menta", (1, 0): "musgo", (0, 0): "neon"}
    for (c, r), nome in cores.items():
        bx = x0 + c * degrau + gap
        by = y_topo + r * degrau
        d.rounded_rectangle([bx, by, bx + lado, by + lado],
                            radius=max(3, int(lado * 0.14)), fill=COR[nome])


def degrade_para_noite(im, y_ini, y_fim, cor=None):
    """Escurece a foto ate a cor de fundo (sem linha, transicao suave)."""
    cor = cor or COR["noite"]
    sobre = Image.new("RGB", im.size, cor)
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    for y in range(y_ini, im.height):
        t = min(1.0, (y - y_ini) / max(1, (y_fim - y_ini)))
        md.line([(0, y), (im.width, y)], fill=int(255 * (t ** 1.6)))
    return Image.composite(sobre, im, mask)


def credito(d, x, y, txt):
    if not txt:
        return
    f = fonte(F_MONO, 20)
    tw = f.getlength(txt)
    d.rounded_rectangle([x, y, x + tw + 24, y + 38], radius=6, fill=COR["noite"])
    d.text((x + 12, y + 7), txt, font=f, fill=COR["nevoa"])


# ---------------------------------------------------------------- fundo
# Fundo "aurora": noite com um brilho suave de cor vindo de um canto,
# mais um grao finissimo que evita faixas no degrade. Nada de linhas,
# grades ou formas soltas: o brilho e o unico elemento do fundo.
BRILHOS = {
    # nome: lista de (cx, cy, raio, cor, intensidade) em fracoes da tela
    "capa": [(1.05, -0.05, 0.95, "teal", 0.85), (-0.1, 1.05, 0.7, "musgo", 0.35)],
    "conteudo": [(1.1, 0.0, 0.85, "teal", 0.55)],
    "conteudo_b": [(-0.1, 1.0, 0.85, "teal", 0.5)],
    "citacao": [(0.0, 0.0, 0.9, "teal", 0.45)],
    "traduzindo": [(1.0, 0.35, 0.8, "ciano", 0.16)],
    "fechamento": [(1.0, 1.05, 1.0, "teal", 0.8), (0.0, -0.1, 0.6, "musgo", 0.3)],
    "numero": [(0.0, 0.0, 1.1, "menta", 0.45)],
}


def fundo(estilo, base="noite"):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    arr = np.zeros((H, W, 3), np.float32) + np.array(COR[base], np.float32)
    for cx, cy, r, nome, k in BRILHOS.get(estilo, []):
        dist = np.sqrt(((xx - cx * W) / W) ** 2 + ((yy - cy * H) / W) ** 2) / r
        a = np.clip(1 - dist, 0, 1) ** 2.2 * k
        cor = np.array(COR[nome], np.float32)
        arr = arr * (1 - a[..., None]) + cor * a[..., None]
    rng = np.random.default_rng(7)
    arr += rng.normal(0, 1.6, (H, W, 1)).astype(np.float32)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


# ---------------------------------------------------------------- icones
# Icones desenhados so com formas cheias (sem contorno, sem traco), dentro
# de um quadrado de lado s. Cor principal ciano, detalhe neon, recorte na
# cor do fundo do azulejo. Para pedir um icone, use o nome em "icone".
CARTAO = (19, 29, 58)       # #131D3A fundo dos cartoes
NOTA = (10, 52, 64)         # #0A3440 fundo da nota (destaque)
AZULEJO = (10, 16, 34)      # fundo do quadrado do icone


def icone(d, nome, x, y, s, fundo_cor=AZULEJO):
    C, N, F = COR["ciano"], COR["neon"], fundo_cor

    def R(x0, y0, x1, y1, r=0.0, c=C):
        d.rounded_rectangle([x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s],
                            radius=int(r * s), fill=c)

    def P(pts, c=C):
        d.polygon([(x + a * s, y + b * s) for a, b in pts], fill=c)

    def E(x0, y0, x1, y1, c=C):
        d.ellipse([x + x0 * s, y + y0 * s, x + x1 * s, y + y1 * s], fill=c)

    if nome == "imagem":
        R(.12, .2, .88, .8, .1)
        P([(.2, .72), (.42, .44), (.58, .62), (.66, .52), (.8, .72)], F)
        E(.58, .28, .72, .42, N)
    elif nome == "video":
        R(.1, .22, .9, .78, .12)
        P([(.42, .36), (.42, .64), (.64, .5)], F)
    elif nome == "audio":
        for i, h in enumerate([.22, .44, .62, .36, .5]):
            cx = .16 + i * .15
            R(cx, .5 - h / 2, cx + .09, .5 + h / 2, .045, N if i == 2 else C)
    elif nome == "celular":
        R(.28, .1, .72, .9, .1)
        R(.34, .2, .66, .7, .04, F)
        E(.45, .75, .55, .85, F)
    elif nome == "alerta":
        P([(.5, .12), (.9, .84), (.1, .84)])
        R(.46, .36, .54, .62, .03, F)
        E(.455, .68, .545, .77, F)
    elif nome == "check":
        E(.1, .1, .9, .9, N)
        P([(.3, .5), (.38, .42), (.46, .52), (.64, .32), (.72, .4), (.46, .66)], F)
    elif nome == "lupa":
        E(.12, .12, .66, .66)
        E(.22, .22, .56, .56, F)
        P([(.56, .62), (.62, .56), (.88, .82), (.82, .88)])
    elif nome == "cadeado":
        E(.28, .1, .72, .58)
        E(.38, .2, .62, .48, F)
        R(.2, .4, .8, .88, .08)
        R(.46, .56, .54, .74, .03, F)
    elif nome == "chat":
        R(.1, .16, .9, .7, .14)
        P([(.24, .66), (.42, .66), (.22, .86)])
        for i in range(3):
            E(.3 + i * .15, .38, .38 + i * .15, .46, F)
    elif nome == "raio":
        P([(.56, .08), (.22, .56), (.46, .56), (.38, .92), (.78, .42), (.54, .42), (.66, .08)], N)
    elif nome == "texto":
        R(.2, .1, .8, .9, .08)
        for i, w in enumerate([.44, .44, .3]):
            R(.3, .28 + i * .16, .3 + w, .35 + i * .16, .03, F)
    elif nome == "salvar":
        P([(.26, .1), (.74, .1), (.74, .9), (.5, .7), (.26, .9)], N)
    elif nome == "enviar":
        P([(.1, .48), (.9, .12), (.6, .9), (.48, .58)])
        P([(.48, .58), (.9, .12), (.42, .52)], N)
    elif nome == "seguir":
        E(.3, .1, .62, .42)
        R(.16, .5, .76, .88, .2)
        R(.74, .2, .82, .5, .02, N)
        R(.63, .31, .93, .39, .02, N)
    elif nome == "robo":
        R(.46, .06, .54, .2, .02)
        E(.43, .04, .57, .16, N)
        R(.14, .2, .86, .8, .16)
        E(.3, .38, .44, .52, F)
        E(.56, .38, .7, .52, F)
        R(.36, .62, .64, .68, .03, F)
    elif nome == "dinheiro":
        E(.1, .1, .9, .9, N)
        f = fonte(F_TITULO, s * .56)
        t = "$"
        d.text((x + s / 2 - f.getlength(t) / 2, y + s * .17), t, font=f, fill=F)
    else:  # "bit": a escada do logo
        g = s * .06
        l = (s * .76 - 2 * g) / 3
        ox, oy = x + s * .12, y + s * .12
        for cx, cy, c in [(0, 2, C), (1, 2, COR["teal"]), (2, 2, COR["musgo"]),
                          (1, 1, COR["menta"]), (2, 1, COR["musgo"]), (2, 0, N)]:
            d.rounded_rectangle([ox + cx * (l + g), oy + cy * (l + g),
                                 ox + cx * (l + g) + l, oy + cy * (l + g) + l],
                                radius=int(l * .15), fill=c)


ICONES = ["imagem", "video", "audio", "celular", "alerta", "check", "lupa",
          "cadeado", "chat", "raio", "texto", "salvar", "enviar", "seguir",
          "robo", "dinheiro", "bit"]


def _item(it):
    if isinstance(it, str):
        return {"texto": it}
    return it


def cartoes(d, x, y, itens, largura, escala=1.0, medir=False):
    """Lista em cartoes: azulejo com icone + texto (e linha de apoio).

    Ate 3 itens: cartoes empilhados na largura toda.
    4 itens: grade 2x2 com o icone em cima. Devolve a altura usada."""
    itens = [_item(i) for i in itens]
    gap = int(20 * escala)
    if len(itens) == 4:
        cw = (largura - gap) / 2
        tt = int(42 * escala)
        ts = int(30 * escala)
        alt = 0
        hs = []
        for it in itens:
            h = 40 + 96 + 28
            h += desenha_texto(d, 0, 0, it["texto"], F_TITULO2, tt, None, medir=True,
                               largura=cw - 80, entre=1.08)
            if it.get("sub"):
                h += 10 + desenha_texto(d, 0, 0, it["sub"], F_CORPO, ts, None, medir=True,
                                        largura=cw - 80)
            hs.append(h + 40)
        linhas = [max(hs[0], hs[1]), max(hs[2], hs[3])]
        alt = sum(linhas) + gap
        if not medir:
            for k, it in enumerate(itens):
                cx = x + (k % 2) * (cw + gap)
                cy = y + (0 if k < 2 else linhas[0] + gap)
                d.rounded_rectangle([cx, cy, cx + cw, cy + linhas[k // 2]], radius=28,
                                    fill=CARTAO)
                d.rounded_rectangle([cx + 40, cy + 40, cx + 136, cy + 136], radius=22,
                                    fill=AZULEJO)
                icone(d, it.get("icone", "bit"), cx + 52, cy + 52, 72)
                ty = cy + 40 + 96 + 28
                ty += desenha_texto(d, cx + 40, ty, it["texto"], F_TITULO2, tt, COR["gelo"],
                                    largura=cw - 80, entre=1.08)
                if it.get("sub"):
                    desenha_texto(d, cx + 40, ty + 10, it["sub"], F_CORPO, ts, COR["nevoa"],
                                  largura=cw - 80)
        return alt
    # empilhados
    tt = int(46 * escala)
    ts = int(34 * escala)
    az = int(100 * escala)
    pad = int(30 * escala)
    larg_txt = largura - 2 * pad - az - 32
    total = 0
    for k, it in enumerate(itens):
        ht = desenha_texto(d, 0, 0, it["texto"], F_TITULO2, tt, None, medir=True,
                           largura=larg_txt, entre=1.08)
        hsub = 0
        if it.get("sub"):
            hsub = 8 + desenha_texto(d, 0, 0, it["sub"], F_CORPO, ts, None, medir=True,
                                     largura=larg_txt)
        h = max(az, ht + hsub) + 2 * pad
        if not medir:
            cy = y + total
            d.rounded_rectangle([x, cy, x + largura, cy + h], radius=28, fill=CARTAO)
            iy = cy + (h - az) / 2
            d.rounded_rectangle([x + pad, iy, x + pad + az, iy + az], radius=int(az * .22),
                                fill=AZULEJO)
            icone(d, it.get("icone", "bit"), x + pad + az * .14, iy + az * .14, az * .72)
            ty = cy + (h - ht - hsub) / 2 - 4
            tx = x + pad + az + 32
            ty += desenha_texto(d, tx, ty, it["texto"], F_TITULO2, tt, COR["gelo"],
                                largura=larg_txt, entre=1.08)
            if it.get("sub"):
                desenha_texto(d, tx, ty + 8, it["sub"], F_CORPO, ts, COR["nevoa"],
                              largura=larg_txt)
        total += h + gap
    return total - gap if itens else 0


def nota(d, x, y, item, largura, medir=False):
    """Cartao de destaque com um bit (ou icone) e uma frase curta."""
    it = _item(item)
    pad = 34
    t = 40
    tem_icone = bool(it.get("icone"))
    lado_ic = 64 if tem_icone else 22
    larg_txt = largura - 2 * pad - lado_ic - 28
    ht = desenha_texto(d, 0, 0, it["texto"], F_CORPO_MED, t, None, medir=True,
                       largura=larg_txt, entre=1.3)
    h = max(ht, lado_ic) + 2 * pad
    if not medir:
        d.rounded_rectangle([x, y, x + largura, y + h], radius=28, fill=NOTA)
        f = fonte(F_CORPO_MED, t)
        asc, _ = f.getmetrics()
        if tem_icone:
            icone(d, it["icone"], x + pad, y + (h - lado_ic) / 2, lado_ic, fundo_cor=NOTA)
            ty = y + (h - ht) / 2
        else:
            ty = y + pad
            cy = ty + asc * 0.62
            d.rounded_rectangle([x + pad, cy - 11, x + pad + 22, cy + 11], radius=4,
                                fill=COR["neon"])
        desenha_texto(d, x + pad + lado_ic + 28, ty, it["texto"], F_CORPO_MED, t,
                      COR["gelo"], largura=larg_txt, entre=1.3)
    return h


class Estouro(Exception):
    pass


# ---------------------------------------------------------------- telas
def tela_capa(tela, cfg, base):
    img = fundo("capa")
    d = ImageDraw.Draw(img)
    tem_img = bool(tela.get("imagem"))
    if tem_img:
        # a foto vira um cartao dentro das margens, igual a tela de conteudo:
        # os quadradinhos do logo so aparecem na quina do cartao, nunca na
        # quina da tela inteira
        IH = int(tela.get("altura_imagem", 560))
        y_foto = MARGEM
        foto, real = imagem_ou_placeholder(tela, base, LARG, IH)
        DG, GAP = 48, 8
        img.paste(foto, (MARGEM, y_foto), mascara_degraus(LARG, IH, DG, 14))
        d = ImageDraw.Draw(img)
        blocos_canto(d, MARGEM + LARG, y_foto, DG, GAP)
        if real and tela.get("credito"):
            credito(d, MARGEM + 20, y_foto + IH - 58, tela["credito"])
        topo_txt = y_foto + IH + 56
    else:
        # sem foto nao tem logo grande: o logo aparece so no rodape
        topo_txt = TOPO
    limite = H - 210
    # monta de baixo para cima: subtitulo, titulo, etiqueta
    sub = tela.get("texto")
    tam_sub = 44
    h_sub = desenha_texto(d, 0, 0, sub, F_CORPO_MED, tam_sub, None, medir=True,
                          entre=1.3) if sub else 0
    gap = 36 if sub else 0
    h_et = 26 * 1.4 + 28 if tela.get("etiqueta") else 0
    disp = limite - topo_txt - h_sub - gap - h_et
    tam = cabe(tela["titulo"], F_TITULO, range(128, 63, -4), LARG, disp, 1.0, 4)
    if tam is None:
        raise Estouro("titulo da capa longo demais: corte palavras")
    h_tit = desenha_texto(d, 0, 0, tela["titulo"], F_TITULO, tam, None,
                          medir=True, entre=1.0)
    y = limite - h_sub - gap - h_tit - h_et
    if tela.get("etiqueta"):
        etiqueta(d, y, tela["etiqueta"])
        y += h_et
    desenha_texto(d, MARGEM, y, tela["titulo"], F_TITULO, tam, COR["gelo"], entre=1.0)
    y += h_tit + gap
    if sub:
        desenha_texto(d, MARGEM, y, sub, F_CORPO_MED, tam_sub, COR["ciano"],
                      cor_destaque=COR["neon"])
    rodape(d, cfg, fonte_txt=tela.get("fonte"))
    return img


def bloco_titulo_corpo(d, y, tela, limite, centralizar=True):
    """Titulo + texto + cartoes (itens) + nota, encolhendo se precisar.

    Sem imagem, o grupo fica centralizado (otico, um pouco acima do meio)
    entre a etiqueta e o rodape. Com imagem, fica logo abaixo dela."""
    tit, txt = tela.get("titulo"), tela.get("texto")
    itens, nt = tela.get("itens") or [], tela.get("nota")
    escolha = None
    for t_tit, t_txt, esc in [(100, 52, 1.18), (96, 50, 1.08), (96, 50, 1.0), (88, 46, 1.0), (80, 44, .94),
                              (72, 42, .9), (64, 40, .86), (58, 38, .82)]:
        h = 0
        if tit:
            h += desenha_texto(d, 0, 0, tit, F_TITULO, t_tit, None, medir=True, entre=1.02)
        if txt:
            h += 40 + desenha_texto(d, 0, 0, txt, F_CORPO, t_txt, None, medir=True)
        if itens:
            h += 56 + cartoes(d, 0, 0, itens, LARG, esc, medir=True)
        if nt:
            h += 56 + nota(d, 0, 0, nt, LARG, medir=True)
        if y + h <= limite:
            escolha = (t_tit, t_txt, esc)
            break
    if not escolha:
        raise Estouro(f"texto longo demais na tela '{tit}': corte palavras ou divida em duas telas")
    t_tit, t_txt, esc = escolha
    if centralizar:
        y = max(y, (y + limite) / 2 - h / 2 - 40)
    if tit:
        y += desenha_texto(d, MARGEM, y, tit, F_TITULO, t_tit, COR["gelo"], entre=1.02)
    if txt:
        y += 40
        y += desenha_texto(d, MARGEM, y, txt, F_CORPO, t_txt, COR["nevoa"],
                           cor_destaque=COR["neon"])
    if itens:
        y += 56
        y += cartoes(d, MARGEM, y, itens, LARG, esc)
    if nt:
        y += 56
        y += nota(d, MARGEM, y, nt, LARG)
    return y


def tela_conteudo(tela, cfg, base):
    img = fundo("conteudo_b" if tela.get("_par") else "conteudo")
    d = ImageDraw.Draw(img)
    y = TOPO
    if tela.get("etiqueta"):
        y += etiqueta(d, y, tela["etiqueta"]) + 44
    else:
        y += 0
    if tela.get("imagem"):
        IH = int(tela.get("altura_imagem", 520))
        foto, real = imagem_ou_placeholder(tela, base, LARG, IH)
        DG, GAP = 48, 8
        img.paste(foto, (MARGEM, int(y)), mascara_degraus(LARG, IH, DG, 14))
        d = ImageDraw.Draw(img)
        blocos_canto(d, MARGEM + LARG, int(y), DG, GAP)
        if real and tela.get("credito"):
            credito(d, MARGEM + 20, y + IH - 58, tela["credito"])
        y += IH + 56
        bloco_titulo_corpo(d, y, tela, LIMITE_CONTEUDO, centralizar=False)
    else:
        bloco_titulo_corpo(d, y, tela, LIMITE_CONTEUDO)
    rodape(d, cfg, fonte_txt=tela.get("fonte"))
    return img


def tela_numero(tela, cfg, base):
    img = fundo("numero", base="neon")
    d = ImageDraw.Draw(img)
    y = TOPO
    if tela.get("etiqueta"):
        etiqueta(d, y, tela["etiqueta"], cor=COR["noite"], cor_bit=COR["noite"])
    num = str(tela["numero"])
    tam = cabe(num, F_TITULO, range(340, 119, -10), LARG, 400, 0.95, 1)
    if tam is None:
        raise Estouro("numero longo demais: use no maximo uns 6 caracteres")
    y = 330
    desenha_texto(d, MARGEM - int(tam * 0.04), y, num, F_TITULO, tam, COR["noite"], entre=0.95)
    y += tam * 1.08 + 30
    if tela.get("titulo"):
        y += desenha_texto(d, MARGEM, y, tela["titulo"], F_TITULO, 60, COR["noite"],
                           entre=1.04, cor_destaque=COR["noite"]) + 28
    if tela.get("texto"):
        t = cabe(tela["texto"], F_CORPO_MED, range(44, 33, -2), LARG, LIMITE_CONTEUDO - y, 1.3)
        if t is None:
            raise Estouro("texto da tela de numero longo demais")
        desenha_texto(d, MARGEM, y, tela["texto"], F_CORPO_MED, t, (20, 60, 40),
                      cor_destaque=COR["noite"], cor_bloco=COR["noite"],
                      cor_texto_bloco=COR["neon"])
    rodape(d, cfg, cor_texto=COR["noite"], mono=COR["noite"], fonte_txt=tela.get("fonte"))
    return img


def tela_citacao(tela, cfg, base):
    img = fundo("citacao", base="noite2")
    d = ImageDraw.Draw(img)
    tam = cabe(tela["citacao"], F_TITULO2, range(78, 43, -2), LARG, 560, 1.12)
    if tam is None:
        raise Estouro("citacao longa demais: corte para uma frase")
    h_aspas = 150
    h_cit = desenha_texto(d, 0, 0, tela["citacao"], F_TITULO2, tam, None, medir=True, entre=1.12)
    h_aut = (48 + 40 if tela.get("autor") else 0) + (38 if tela.get("cargo") else 0)
    h = h_aspas + h_cit + h_aut
    y = max(TOPO, (TOPO + LIMITE_CONTEUDO) / 2 - h / 2 - 30)
    fq = fonte(F_TITULO, 340)
    d.text((MARGEM - 12, y - 70), "\u201c", font=fq, fill=COR["ciano"])
    y += h_aspas
    y += desenha_texto(d, MARGEM, y, tela["citacao"], F_TITULO2, tam, COR["gelo"], entre=1.12)
    if tela.get("autor"):
        y += 48
        d.text((MARGEM, y), tela["autor"], font=fonte(F_MONO_B, 32), fill=COR["neon"])
        y += 40
    if tela.get("cargo"):
        d.text((MARGEM, y + 6), tela["cargo"], font=fonte(F_MONO, 26), fill=COR["nevoa"])
    rodape(d, cfg, fonte_txt=tela.get("fonte"))
    return img


def tela_traduzindo(tela, cfg, base):
    """A tela-assinatura: pega o jargao e traduz em bom portugues."""
    img = fundo("traduzindo")
    d = ImageDraw.Draw(img)
    etiqueta(d, TOPO, tela.get("etiqueta", "Traduzindo"))
    termo = "[" + tela["termo"].replace("[", "").replace("]", "") + "]"
    tam = cabe(termo, F_TITULO, range(104, 55, -4), LARG, 300, 1.22)
    if tam is None:
        raise Estouro("termo longo demais")
    h_termo = desenha_texto(d, 0, 0, termo, F_TITULO, tam, None, medir=True, entre=1.22)
    topo = TOPO + 100
    t = None
    for t_try in range(60, 37, -2):
        h_exp = desenha_texto(d, 0, 0, tela["explicacao"], F_TITULO2, t_try, None,
                              medir=True, entre=1.15)
        h = h_termo + 60 + 64 + h_exp
        if topo + h <= LIMITE_CONTEUDO:
            t = t_try
            break
    if t is None:
        raise Estouro("explicacao longa demais")
    y = max(topo, (topo + LIMITE_CONTEUDO) / 2 - h / 2 - 30)
    y += desenha_texto(d, MARGEM, y, termo, F_TITULO, tam, COR["gelo"], entre=1.22) + 60
    d.text((MARGEM, y), "em bom portugu\u00eas:", font=fonte(F_MONO_B, 30), fill=COR["nevoa"])
    y += 64
    desenha_texto(d, MARGEM, y, tela["explicacao"], F_TITULO2, t, COR["gelo"], entre=1.15)
    rodape(d, cfg, fonte_txt=tela.get("fonte"))
    return img


def tela_fechamento(tela, cfg, base):
    """Fecha o carrossel: pergunta curta, acoes em cartoes e a assinatura
    (logo grande + @) no lugar do rodape."""
    img = fundo("fechamento")
    d = ImageDraw.Draw(img)
    titulo = tela.get("titulo", "Curtiu?")
    padrao = [{"texto": "Salva pra ler de novo", "icone": "salvar"},
              {"texto": "Manda pra quem precisa ver", "icone": "enviar"},
              {"texto": "Segue pra entender IA sem complicação", "icone": "seguir"}]
    itens = tela.get("itens") or padrao
    tam = cabe(titulo, F_TITULO, range(140, 79, -6), LARG, 300, 1.0, 2)
    # assinatura
    lado = 46
    larg_logo = 3 * lado + 2 * lado * 0.22
    f = fonte(F_MONO_B, 36)
    asc, desc = f.getmetrics()
    yl = BASE_RODAPE - larg_logo
    if cfg.get("rodape", "direita") == "direita":
        xl = W - MARGEM - larg_logo
        blocos_logo(d, xl, yl, lado)
        d.text((xl - 28, BASE_RODAPE), cfg["handle"], font=f, fill=COR["gelo"],
               anchor="rs")
    else:
        blocos_logo(d, MARGEM, yl, lado)
        d.text((MARGEM + larg_logo + 28, BASE_RODAPE), cfg["handle"], font=f,
               fill=COR["gelo"], anchor="ls")
    lim = yl - 80
    h = desenha_texto(d, 0, 0, titulo, F_TITULO, tam, None, medir=True, entre=1.0)
    h += 56 + cartoes(d, 0, 0, itens, LARG, 1.12, medir=True)
    y = max(TOPO + 40, (TOPO + lim) / 2 - h / 2)
    y += desenha_texto(d, MARGEM, y, titulo, F_TITULO, tam, COR["gelo"], entre=1.0)
    cartoes(d, MARGEM, y + 56, itens, LARG, 1.12)
    return img


TIPOS = {
    "capa": tela_capa,
    "conteudo": tela_conteudo,
    "numero": tela_numero,
    "citacao": tela_citacao,
    "traduzindo": tela_traduzindo,
    "fechamento": tela_fechamento,
}


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    roteiro, saida = sys.argv[1], sys.argv[2]
    base = os.path.dirname(os.path.abspath(roteiro))
    with open(roteiro, encoding="utf-8") as fh:
        cfg = json.load(fh)
    cfg.setdefault("handle", "@sigabitabit")
    os.makedirs(saida, exist_ok=True)
    erros = 0
    n_cont = 0
    for i, tela in enumerate(cfg["telas"], 1):
        if tela.get("tipo", "conteudo") == "conteudo":
            tela["_par"] = n_cont % 2 == 1
            n_cont += 1
        tipo = tela.get("tipo", "conteudo")
        if tipo not in TIPOS:
            print(f"tela {i}: tipo desconhecido '{tipo}'. Use: {', '.join(TIPOS)}")
            erros += 1
            continue
        try:
            cfg_t = dict(cfg, rodape=tela.get("rodape", tela.get("_rodape", cfg.get("rodape", "direita"))))
            im = TIPOS[tipo](tela, cfg_t, base)
        except Estouro as e:
            print(f"tela {i} ({tipo}): {e}")
            erros += 1
            continue
        nome = os.path.join(saida, f"tela-{i:02d}.png")
        im.save(nome, optimize=True)
        print(f"ok  {nome}")
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
