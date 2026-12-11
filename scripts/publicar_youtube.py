"""Envia o Short para o YouTube pela YouTube Data API v3.

Uso: python scripts/publicar_youtube.py posts/AAAA-MM-DD
Variáveis: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
Opcional: YT_PRIVACIDADE (public, unlisted ou private; padrão public)
"""
import json
import os
import sys
from pathlib import Path

import requests


def token_de_acesso():
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"],
        "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }, timeout=60)
    if not r.ok:
        raise RuntimeError(f"Google recusou o token: {r.text}")
    return r.json()["access_token"]


def publicar(pasta: Path):
    c = json.loads((pasta / "publicacao.json").read_text())
    video = pasta / "short.mp4"
    titulo = c["short"]["titulo"].strip()[:90] + " #Shorts"
    fontes = "\n".join(f"- {f['url']}" for f in c["fontes"])
    descricao = f"{c['short']['descricao']}\n\nFontes:\n{fontes}\n\n" + " ".join(c["hashtags"][:5])
    meta = {
        "snippet": {"title": titulo[:100], "description": descricao[:4900],
                    "categoryId": "28", "defaultLanguage": "pt-BR"},
        "status": {"privacyStatus": os.environ.get("YT_PRIVACIDADE", "public"),
                   "selfDeclaredMadeForKids": False},
    }
    token = token_de_acesso()
    inicio = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "X-Upload-Content-Type": "video/mp4",
                 "X-Upload-Content-Length": str(video.stat().st_size)},
        data=json.dumps(meta), timeout=60)
    if not inicio.ok:
        raise RuntimeError(f"YouTube recusou o envio: {inicio.text}")
    envio = requests.put(inicio.headers["Location"], data=video.read_bytes(),
                         headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"},
                         timeout=600)
    if not envio.ok:
        raise RuntimeError(f"Falha no upload: {envio.text}")
    vid = envio.json()["id"]
    link = f"https://youtube.com/shorts/{vid}"
    (pasta / "youtube.txt").write_text(link + "\n")
    print(f"Publicado no YouTube: {link}")


if __name__ == "__main__":
    publicar(Path(sys.argv[1]))
