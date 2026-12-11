"""Teste local sem chaves: gera o roteiro de exemplo do Duet pelo caminho do publicador.

python tests/testar.py
Confere que: os arquivos do Duet estão intactos, as 7 telas saem idênticas às do
gerar.py chamado direto, os JPEGs para o Instagram existem e o Short tem 7 quadros
e dura menos de 60 s.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import rodar  # noqa: E402

ORIGINAIS = json.loads((RAIZ / "design_system" / "ORIGINAIS.json").read_text())
for nome, h in ORIGINAIS.items():
    atual = hashlib.sha256((RAIZ / "design_system" / nome).read_bytes()).hexdigest()
    assert atual == h, f"{nome} foi alterado em relação ao arquivo do Duet"

tmp = Path(tempfile.mkdtemp())
direto = tmp / "direto"
subprocess.run([sys.executable, RAIZ / "design_system" / "gerar.py",
                RAIZ / "design_system" / "exemplo" / "roteiro.json", direto], check=True,
               capture_output=True)

pasta = tmp / "posts" / "2026-01-01"
pasta.mkdir(parents=True)
rot = json.loads((RAIZ / "design_system" / "exemplo" / "roteiro.json").read_text())
rot["telas"][0].pop("imagem")
(pasta / "roteiro.json").write_text(json.dumps(rot, ensure_ascii=False))
rot_dir = json.loads((RAIZ / "design_system" / "exemplo" / "roteiro.json").read_text())
rot_dir["telas"][0].pop("imagem")
(tmp / "rot_direto.json").write_text(json.dumps(rot_dir, ensure_ascii=False))
subprocess.run([sys.executable, RAIZ / "design_system" / "gerar.py", tmp / "rot_direto.json",
                direto], check=True, capture_output=True)

rodar.gerar_telas(pasta)
for i in range(1, 8):
    a = Image.open(direto / f"tela-{i:02d}.png")
    b = Image.open(pasta / "carrossel" / f"tela-{i:02d}.png")
    assert ImageChops.difference(a.convert("RGB"), b.convert("RGB")).getbbox() is None, f"tela {i} diferente"
    assert (pasta / "carrossel" / f"tela-{i:02d}.jpg").exists()

subprocess.run([sys.executable, RAIZ / "scripts" / "montar_short.py", pasta], check=True)
assert len(list((pasta / "short").glob("quadro-*.png"))) == 7
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", pasta / "short.mp4"]))
assert 20 < dur < 60, dur
assert Image.open(pasta / "short" / "quadro-01.png").size == (1080, 1920)
shutil.rmtree(tmp)
print("Tudo certo: 7 telas idênticas ao gerar.py do Duet, JPEGs prontos e Short de", round(dur), "s.")
