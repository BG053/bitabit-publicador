# Bit a Bit: publicador diário

Publica sozinho, todo dia, o carrossel do @sigabitabit no Instagram e o Short no YouTube, com o
visual do design system do Duet.

## Como funciona (sem custo)

| Horário (Brasília) | O que acontece |
|---|---|
| 07:43 | A **tarefa agendada do Claude** (já incluída na sua assinatura) busca as notícias de IA das últimas 24 h, escreve o roteiro seguindo o `DESIGN-SYSTEM.md`, confere com o `gerar.py` que tudo cabe e envia `posts/AAAA-MM-DD/roteiro.json` e `publicacao.json` para este repositório. |
| logo depois | O GitHub (grátis em repositório público) pega a foto da capa no Pexels, gera as telas com o `gerar.py` do Duet e monta o Short com as peças do `shorts.py`. Fica como prévia em `posts/AAAA-MM-DD/`. |
| 10:17 | **Publica** o carrossel no Instagram e o Short no YouTube (as APIs da Meta e do Google são gratuitas). |

Entre a prévia e as 10:17 você pode conferir as telas em `posts/AAAA-MM-DD/carrossel/`. Para **não publicar** naquele dia, abra `posts/AAAA-MM-DD/publicacao.json` no GitHub e troque `"publicar": true` por `"publicar": false`. Você também pode editar a legenda ali.

Opcional e pago: com o secret `ANTHROPIC_API_KEY`, o próprio GitHub escreve o roteiro quando a tarefa do Claude não enviar nada.

## Botão manual

Aba **Actions** → **Bit a Bit diário** → **Run workflow**:
- `ensaio`: gera tudo e não publica nada (bom para o primeiro teste);
- `preparar`: igual ao ensaio, numa data escolhida;
- `publicar`: publica o que já está preparado (escolha Instagram, YouTube ou os dois);
- `tudo`: prepara e publica na hora.

## Chaves

Settings → Secrets and variables → Actions → **New repository secret**. Nunca mande essas chaves por chat.

| Secret | Para quê | De onde vem |
|---|---|---|
| `ANTHROPIC_API_KEY` | opcional e pago: reserva para escrever o roteiro | console.anthropic.com → API Keys |
| `PEXELS_API_KEY` | foto da capa (opcional) | pexels.com/api |
| `IG_USER_ID` e `META_ACCESS_TOKEN` | Instagram | veja abaixo |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET` e `YT_REFRESH_TOKEN` | YouTube | veja abaixo |

Sem a chave do Pexels, a capa sai só com texto, como o design system prevê. Sem as chaves do Instagram ou do YouTube, aquela publicação é pulada e o resto roda normalmente.

Variáveis opcionais (aba *Variables*): `YT_PRIVACIDADE` (`public`, `unlisted` ou `private`; comece com `private` para revisar) e `MODELO`.

### Instagram
1. Deixe o @sigabitabit como **conta profissional** e conecte a conta a uma **Página do Facebook**.
2. Em developers.facebook.com, crie um app do tipo **Empresa** e adicione o produto **Instagram** (com login do Facebook).
3. No **Graph API Explorer**, gere um token com `instagram_basic`, `instagram_content_publish`, `pages_show_list` e `pages_read_engagement`, e estenda para longa duração na ferramenta de depuração de token. Ele vira o `META_ACCESS_TOKEN`.
4. No Explorer, `GET /me/accounts?fields=instagram_business_account`: o número em `instagram_business_account.id` é o `IG_USER_ID`.

O token dura cerca de 60 dias. Quando vencer, a publicação no Instagram falha e você gera outro.

### YouTube
1. Em console.cloud.google.com, crie um projeto e ative a **YouTube Data API v3**.
2. Configure a tela de consentimento OAuth (Externo) e **publique o app**. Sem isso o token vence em 7 dias.
3. Crie uma credencial **ID do cliente OAuth → App para computador** e baixe como `client_secret.json`.
4. No seu computador: `pip install google-auth-oauthlib` e `python scripts/obter_token_youtube.py`. Entre com a conta do canal e copie os três valores.

Até o Google aprovar a auditoria da API, os vídeos podem ficar privados.

## Arquivos

- `design_system/`: os arquivos do Duet **sem nenhuma alteração** (`gerar.py`, `shorts.py`, `DESIGN-SYSTEM.md`, `exemplo/roteiro.json`). As fontes em `fontes/` são as versões oficiais do Google Fonts (Bricolage Grotesque 800/700, Inter 400/500 e JetBrains Mono 500/700). Quando o design mudar no Duet, troque esses arquivos e atualize `ORIGINAIS.json`.
- `scripts/`: roteiro (`gerar_roteiro.py`), foto (`foto_pexels.py`), Short (`montar_short.py`), publicação e o `rodar.py` que junta tudo.
- `tests/testar.py`: confere que as telas saem idênticas às do `gerar.py` direto e que o Short fica certo.

## Observações
- O repositório é público porque o Instagram só aceita imagem de link aberto. As chaves ficam nos Secrets.
- O Short sai sem narração (texto na tela e áudio mudo). Um `narracao.mp3` na pasta do dia vira o áudio.
