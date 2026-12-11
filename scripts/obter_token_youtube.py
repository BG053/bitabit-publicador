"""Roda UMA vez no seu computador para pegar o YT_REFRESH_TOKEN.

1. pip install google-auth-oauthlib
2. Baixe o arquivo de credenciais OAuth (tipo "App para computador") do Google Cloud
   e salve como client_secret.json na mesma pasta.
3. python obter_token_youtube.py
4. Entre com a conta do canal Bit a Bit e autorize. O refresh token aparece no terminal.
"""
from google_auth_oauthlib.flow import InstalledAppFlow

fluxo = InstalledAppFlow.from_client_secrets_file(
    "client_secret.json", scopes=["https://www.googleapis.com/auth/youtube.upload"])
cred = fluxo.run_local_server(port=0, access_type="offline", prompt="consent")
print("\nYT_CLIENT_ID     =", cred.client_id)
print("YT_CLIENT_SECRET =", cred.client_secret)
print("YT_REFRESH_TOKEN =", cred.refresh_token)
