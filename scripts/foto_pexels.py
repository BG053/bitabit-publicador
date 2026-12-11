"""Busca a foto da capa no Pexels, como pede o design system.

Uso: python scripts/foto_pexels.py posts/AAAA-MM-DD
Sem PEXELS_API_KEY ou sem foto boa, a capa fica só com texto (sem o campo "imagem").
"""
import json
import os
import sys
from pathlib import Path

import requests


def main(pasta: Path):
    rot_p, pub = pasta / "roteiro.json", json.loads((pasta / "publicacao.json").read_text())
    rot = json.loads(rot_p.read_text())
    capa = rot["telas"][0]
    capa.pop("imagem", None)
    capa.pop("credito", None)
    chave = os.environ.get("PEXELS_API_KEY")
    if not chave:
        print("Sem PEXELS_API_KEY: capa sem foto.")
    else:
        try:
            r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": chave},
                             params={"query": pub.get("foto_busca") or pub["tema"], "per_page": 15,
                                     "orientation": "square", "size": "large"}, timeout=60)
            r.raise_for_status()
            fotos = [f for f in r.json().get("photos", []) if f["width"] >= 1200]
            if fotos:
                f = fotos[0]
                (pasta / "foto.jpg").write_bytes(
                    requests.get(f["src"]["large2x"], timeout=120).content)
                capa["imagem"] = "foto.jpg"
                capa["credito"] = f"Foto: {f['photographer']} / Pexels"
                (pasta / "creditos.txt").write_text(
                    f"{f['photographer']} ({f['photographer_url']})\n{f['url']}\nLicença Pexels: uso livre\n")
                print(f"Foto: {f['url']}")
            else:
                print("Nenhuma foto boa no Pexels: capa sem foto.")
        except Exception as e:
            print(f"Pexels falhou ({e}): capa sem foto.")
    rot_p.write_text(json.dumps(rot, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
