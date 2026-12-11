"""Roda as etapas do dia.

python scripts/rodar.py preparar [AAAA-MM-DD]
    roteiro (Claude + busca na web) -> foto (Pexels) -> telas (gerar.py do Duet) -> Short
python scripts/rodar.py publicar [AAAA-MM-DD] [ambos|instagram|youtube] [URL_BASE]
    publica o que está em posts/AAAA-MM-DD, se "publicar" estiver true em publicacao.json
"""
import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
PY = sys.executable


def run(*args, check=True):
    r = subprocess.run([PY, *map(str, args)], cwd=RAIZ, capture_output=True, text=True)
    print(r.stdout, end="")
    print(r.stderr, end="", file=sys.stderr)
    if check and r.returncode:
        raise SystemExit(f"Falhou: {' '.join(map(str, args))}")
    return r


def gerar_telas(pasta: Path):
    saida = pasta / "carrossel"
    for tentativa in range(3):
        if saida.exists():
            for f in saida.iterdir():
                f.unlink()
        r = run(RAIZ / "design_system" / "gerar.py", pasta / "roteiro.json", saida, check=False)
        if r.returncode == 0:
            break
        if tentativa == 2 or not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("O gerar.py recusou telas (texto longo demais):\n" + r.stdout)
        erros = "\n".join(l for l in r.stdout.splitlines() if not l.startswith("ok"))
        (pasta / ".erros.txt").write_text(erros)
        run(RAIZ / "scripts" / "gerar_roteiro.py", pasta, pasta / ".erros.txt")
        run(RAIZ / "scripts" / "foto_pexels.py", pasta)
    (pasta / ".erros.txt").unlink(missing_ok=True)
    # o Instagram só aceita JPEG
    for png in sorted(saida.glob("tela-*.png")):
        Image.open(png).convert("RGB").save(png.with_suffix(".jpg"), quality=95)


def preparar(pasta: Path):
    import os
    if (pasta / "roteiro.json").exists() and (pasta / "publicacao.json").exists():
        print("Roteiro do dia já veio da rotina do Claude.")
    elif os.environ.get("ANTHROPIC_API_KEY"):
        run(RAIZ / "scripts" / "gerar_roteiro.py", pasta)
    else:
        raise SystemExit(f"Não há roteiro em {pasta}: a rotina das 7h43 ainda não enviou o post de hoje.")
    if not (pasta / "foto.jpg").exists():
        run(RAIZ / "scripts" / "foto_pexels.py", pasta)
    gerar_telas(pasta)
    run(RAIZ / "scripts" / "montar_short.py", pasta)


def publicar(pasta: Path, destino: str, url_base: str):
    pub = json.loads((pasta / "publicacao.json").read_text())
    if not pub.get("publicar", True):
        print('"publicar" está false em publicacao.json: nada foi publicado hoje.')
        return
    import os
    if not (os.environ.get("IG_USER_ID") and os.environ.get("META_ACCESS_TOKEN")):
        print("Chaves do Instagram não cadastradas: Instagram pulado.")
        destino = {"ambos": "youtube", "instagram": "nenhum"}.get(destino, destino)
    if not os.environ.get("YT_REFRESH_TOKEN"):
        print("Chaves do YouTube não cadastradas: YouTube pulado.")
        destino = {"ambos": "instagram", "youtube": "nenhum"}.get(destino, destino)
    if destino in ("ambos", "instagram"):
        if (pasta / "instagram.txt").exists():
            print("Instagram já publicado hoje.")
        else:
            run(RAIZ / "scripts" / "publicar_instagram.py", pasta, url_base)
    if destino in ("ambos", "youtube"):
        if (pasta / "youtube.txt").exists():
            print("YouTube já publicado hoje.")
        else:
            run(RAIZ / "scripts" / "publicar_youtube.py", pasta)


if __name__ == "__main__":
    modo = sys.argv[1]
    data = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else \
        dt.datetime.now(ZoneInfo("America/Sao_Paulo")).strftime("%Y-%m-%d")
    pasta = RAIZ / "posts" / data
    if modo == "preparar":
        preparar(pasta)
    elif modo == "publicar":
        publicar(pasta, sys.argv[3] if len(sys.argv) > 3 else "ambos",
                 sys.argv[4] if len(sys.argv) > 4 else "")
