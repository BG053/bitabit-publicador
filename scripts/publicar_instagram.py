"""Publica o carrossel no Instagram pela API oficial (Instagram Graph API).

Uso: python scripts/publicar_instagram.py posts/AAAA-MM-DD URL_BASE
URL_BASE é o endereço público onde as imagens estão (o Instagram baixa de lá),
por exemplo https://raw.githubusercontent.com/USUARIO/REPO/COMMIT

Variáveis: IG_USER_ID, META_ACCESS_TOKEN
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

API = "https://graph.facebook.com/v21.0"


def chamar(metodo, caminho, **params):
    params["access_token"] = os.environ["META_ACCESS_TOKEN"]
    r = requests.request(metodo, f"{API}/{caminho}", params=params, timeout=120)
    if not r.ok:
        raise RuntimeError(f"Instagram respondeu {r.status_code}: {r.text}")
    return r.json()


def esperar_pronto(container_id):
    for _ in range(30):
        st = chamar("GET", container_id, fields="status_code")["status_code"]
        if st == "FINISHED":
            return
        if st == "ERROR":
            raise RuntimeError(f"Instagram recusou a mídia {container_id}")
        time.sleep(5)
    raise TimeoutError("Instagram demorou demais para processar as imagens")


def publicar(pasta: Path, url_base: str):
    ig = os.environ["IG_USER_ID"]
    c = json.loads((pasta / "publicacao.json").read_text())
    rel = pasta.resolve().relative_to(Path(__file__).resolve().parent.parent).as_posix()
    imagens = sorted((pasta / "carrossel").glob("tela-*.jpg"))[:10]

    filhos = []
    for img in imagens:
        url = f"{url_base.rstrip('/')}/{rel}/carrossel/{img.name}"
        filhos.append(chamar("POST", f"{ig}/media", image_url=url, is_carousel_item="true")["id"])
    for f in filhos:
        esperar_pronto(f)

    legenda = c["legenda"].strip() + "\n\n" + " ".join(c["hashtags"])
    carrossel = chamar("POST", f"{ig}/media", media_type="CAROUSEL",
                       children=",".join(filhos), caption=legenda[:2200])["id"]
    esperar_pronto(carrossel)
    post = chamar("POST", f"{ig}/media_publish", creation_id=carrossel)["id"]
    link = chamar("GET", post, fields="permalink").get("permalink", post)
    (pasta / "instagram.txt").write_text(link + "\n")
    print(f"Publicado no Instagram: {link}")


if __name__ == "__main__":
    publicar(Path(sys.argv[1]), sys.argv[2])
