"""Tres opcoes de capa para os Shorts (1080x1920) no visual do Bit a Bit.
Uso: python3 shorts.py pasta-de-saida/
Area segura: o YouTube cobre a parte de baixo (titulo e canal) e a coluna
da direita (botoes). Por isso o texto fica entre y 220 e 1500, com largura
de 820 px a partir da margem esquerda, e a assinatura vai a ESQUERDA."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import gerar as g
from PIL import ImageDraw

g.H = 1920
W, H, M = g.W, g.H, g.MARGEM
LT = 820          # largura do texto
LIMITE = 1350     # base do bloco de texto
BASE_SIG = 1510   # linha de base da assinatura
AQUI = os.path.dirname(os.path.abspath(__file__))


def assinatura(d):
    lado = 24
    tam = 3 * lado + 2 * lado * 0.22
    g.blocos_logo(d, M, BASE_SIG - tam, lado)
    d.text((M + tam + 24, BASE_SIG), "@sigabitabit", font=g.fonte(g.F_MONO_B, 34),
           fill=g.COR["gelo"], anchor="ls")


def bloco_texto(d, etq, titulo, sub, topo, tams=range(150, 79, -4)):
    tam_sub = 46
    h_sub = g.desenha_texto(d, 0, 0, sub, g.F_CORPO_MED, tam_sub, None, largura=LT,
                            medir=True, entre=1.3) if sub else 0
    h_et = 26 * 1.4 + 32
    disp = LIMITE - topo - h_sub - 40 - h_et
    tam = g.cabe(titulo, g.F_TITULO, tams, LT, disp, 1.0, 5)
    h_tit = g.desenha_texto(d, 0, 0, titulo, g.F_TITULO, tam, None, largura=LT,
                            medir=True, entre=1.0)
    y = LIMITE - h_sub - 40 - h_tit - h_et
    g.etiqueta(d, y, etq)
    y += h_et
    y += g.desenha_texto(d, M, y, titulo, g.F_TITULO, tam, g.COR["gelo"], largura=LT,
                         entre=1.0) + 40
    if sub:
        g.desenha_texto(d, M, y, sub, g.F_CORPO_MED, tam_sub, g.COR["ciano"], largura=LT)


def opcao_manchete():
    img = g.fundo("capa")
    d = ImageDraw.Draw(img)
    # sem foto nao tem logo grande: so a assinatura
    bloco_texto(d, "IA · Básico", "O que é um *agente* de IA?",
                "Em menos de um minuto", 220)
    assinatura(d)
    return img


def opcao_foto():
    # foto em cartao dentro das margens; os quadradinhos do logo so na quina
    # do cartao, nunca na quina da tela
    img = g.fundo("capa")
    IH, DG, GAP, Y = 700, 56, 9, 180
    foto, _ = g.imagem_ou_placeholder({"imagem": "fotos-teste/teste-b.jpg"}, AQUI,
                                      g.LARG, IH)
    img.paste(foto, (M, Y), g.mascara_degraus(g.LARG, IH, DG, 16))
    d = ImageDraw.Draw(img)
    g.blocos_canto(d, M + g.LARG, Y, DG, GAP)
    g.credito(d, M + 20, Y + IH - 58, "Foto: imagem de teste")
    bloco_texto(d, "IA · Imagens", "Essa foto é *real* ou foi feita por IA?",
                "O Google te ajuda a descobrir", Y + IH + 60)
    assinatura(d)
    return img


def opcao_traduzindo():
    img = g.fundo("traduzindo")
    d = ImageDraw.Draw(img)
    topo = 300
    g.etiqueta(d, topo, "Traduzindo")
    y = topo + 200
    y += g.desenha_texto(d, M, y, "[Alucinação]", g.F_TITULO, 128, g.COR["gelo"],
                         largura=LT, entre=1.22) + 80
    d.text((M, y), "em bom português:", font=g.fonte(g.F_MONO_B, 38),
           fill=g.COR["nevoa"])
    y += 90
    g.desenha_texto(d, M, y, "Quando a IA inventa uma resposta e fala com "
                    "*toda a certeza*.", g.F_TITULO2, 76, g.COR["gelo"], largura=LT,
                    entre=1.15)
    assinatura(d)
    return img


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for nome, fn in [("short-a-manchete", opcao_manchete), ("short-b-foto", opcao_foto),
                     ("short-c-traduzindo", opcao_traduzindo)]:
        fn().save(os.path.join(out, nome + ".png"))
        print("ok ", nome)
