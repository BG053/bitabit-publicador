"""Quadros do Short (1080x1920) e o vídeo, com as peças do shorts.py e do gerar.py do Duet.

Uso: python scripts/montar_short.py posts/AAAA-MM-DD
- Capa: opção B (foto em cartão com a quina do logo) quando há foto; senão A (manchete).
- Telas "traduzindo" viram a opção C; as outras viram etiqueta + título + texto.
- Assinatura à esquerda e texto dentro da área segura, como manda o design system.
Roda em processo separado porque o shorts.py muda a altura do gerar.py para 1920.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "design_system"))
import shorts as s  # noqa: E402  (define g.H = 1920)
from PIL import ImageDraw  # noqa: E402

g = s.g
SEG_POR_QUADRO = 4.5


def limpo(t):
    return re.sub(r"[*\[\]]", "", t or "")


def bloco(estilo, etq, titulo, sub, topo=220):
    img = g.fundo(estilo)
    d = ImageDraw.Draw(img)
    try:
        s.bloco_texto(d, etq, titulo, sub, topo)
    except Exception:
        img = g.fundo(estilo)
        d = ImageDraw.Draw(img)
        s.bloco_texto(d, etq, titulo, "", topo)
    s.assinatura(d)
    return img


def capa(tela, pasta):
    if not tela.get("imagem"):
        return bloco("capa", tela.get("etiqueta", "Bit a Bit"), tela["titulo"], tela.get("texto", ""))
    img = g.fundo("capa")
    IH, DG, GAP, Y = 700, 56, 9, 180
    foto, real = g.imagem_ou_placeholder(tela, str(pasta), g.LARG, IH)
    img.paste(foto, (s.M, Y), g.mascara_degraus(g.LARG, IH, DG, 16))
    d = ImageDraw.Draw(img)
    g.blocos_canto(d, s.M + g.LARG, Y, DG, GAP)
    if real:
        g.credito(d, s.M + 20, Y + IH - 58, tela.get("credito", ""))
    s.bloco_texto(d, tela.get("etiqueta", "Bit a Bit"), tela["titulo"], tela.get("texto", ""), Y + IH + 60)
    s.assinatura(d)
    return img


def traduzindo(tela):
    img = g.fundo("traduzindo")
    d = ImageDraw.Draw(img)
    topo = 300
    g.etiqueta(d, topo, "Traduzindo")
    y = topo + 200
    termo = tela["termo"] if "[" in tela["termo"] else f"[{tela['termo']}]"
    tam = g.cabe(termo, g.F_TITULO, range(128, 71, -4), s.LT, 420, 1.22, 3) or 72
    y += g.desenha_texto(d, s.M, y, termo, g.F_TITULO, tam, g.COR["gelo"], largura=s.LT, entre=1.22) + 80
    d.text((s.M, y), "em bom português:", font=g.fonte(g.F_MONO_B, 38), fill=g.COR["nevoa"])
    y += 90
    tam2 = g.cabe(tela["explicacao"], g.F_TITULO2, range(76, 47, -4), s.LT, s.LIMITE - y, 1.15) or 48
    g.desenha_texto(d, s.M, y, tela["explicacao"], g.F_TITULO2, tam2, g.COR["gelo"], largura=s.LT, entre=1.15)
    s.assinatura(d)
    return img


def quadro(tela, pasta):
    tipo = tela.get("tipo", "conteudo")
    if tipo == "capa":
        return capa(tela, pasta)
    if tipo == "traduzindo":
        return traduzindo(tela)
    if tipo == "numero":
        return bloco("numero_short", tela.get("etiqueta", "Em números"),
                     f"*{limpo(tela['numero'])}* {limpo(tela.get('titulo'))}", limpo(tela.get("texto")))
    if tipo == "citacao":
        return bloco("citacao", "Quem disse", f"“{limpo(tela['citacao'])}”",
                     ", ".join(x for x in (tela.get("autor"), tela.get("cargo")) if x))
    if tipo == "fechamento":
        return bloco("fechamento", "Bit a Bit", "Segue pra entender IA *sem complicação*",
                     "Todo dia, tecnologia sem jargão")
    return bloco("conteudo", tela.get("etiqueta", "Bit a Bit"), tela.get("titulo", ""),
                 limpo(tela.get("texto")))


def main(pasta: Path):
    rot = json.loads((pasta / "roteiro.json").read_text())
    g.BRILHOS.setdefault("numero_short", g.BRILHOS["numero"])
    saida = pasta / "short"
    saida.mkdir(exist_ok=True)
    for f in saida.glob("*.png"):
        f.unlink()
    quadros = []
    for i, tela in enumerate(rot["telas"], 1):
        nome = saida / f"quadro-{i:02d}.png"
        quadro(tela, pasta).save(nome)
        quadros.append(nome)
    lista = saida / "lista.txt"
    linhas = []
    for q in quadros:
        linhas += [f"file '{q.name}'", f"duration {SEG_POR_QUADRO}"]
    linhas.append(f"file '{quadros[-1].name}'")
    lista.write_text("\n".join(linhas) + "\n")
    video = pasta / "short.mp4"
    audio = pasta / "narracao.mp3"
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lista)]
    cmd += ["-i", str(audio)] if audio.exists() else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    cmd += ["-shortest", "-c:a", "aac", "-b:a", "160k", "-vf", "fps=30,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-t", "59",
            "-movflags", "+faststart", str(video)]
    subprocess.run(cmd, check=True, capture_output=True)
    lista.unlink()
    print(f"{len(quadros)} quadros e vídeo em {video}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
