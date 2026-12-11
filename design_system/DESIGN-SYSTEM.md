# Bit a Bit · Design system dos posts

Carrossel do Instagram (@sigabitabit), notícias de IA e tecnologia sem jargão.
Formato 1080 x 1350 (4:5). Tudo aqui é gerado por `gerar.py`.

## Regras fixas (pedido do Bernardo)
- Nenhum traço, linha ou hífen decorativo.
- Nenhuma seta de "arraste" e nenhuma numeração de página (1/6, 2/6...).
- Fundo que chama atenção sem poluir: só o brilho suave de cor num canto.
- Parecer feito por designer: poucas fontes, muito respiro, hierarquia clara.

## Cores
| Nome | Hex | Uso |
|---|---|---|
| Noite | #0A1022 | fundo padrão |
| Superfície | #121B35 | fundo da citação |
| Cartão | #131D3A | cartões de lista |
| Nota | #0A3440 | cartão de destaque (nota) |
| Gelo | #EEF3FF | títulos e texto principal |
| Névoa | #8D9BBF | texto de apoio, rodapé |
| Ciano | #00E5FF | etiqueta, ícones, bloco marcado |
| Menta | #1EF2C4 | logo, brilho da tela de número |
| Verde neon | #3DFF88 | palavra em destaque, fundo da tela de número |
| Teal / Musgo | #117868 / #1F7A4D | só no logo e no brilho do fundo |

## Fontes (Google Fonts, licença livre; arquivos em `fontes/`)
- Títulos: Bricolage Grotesque ExtraBold (800) e Bold (700).
- Texto: Inter Regular (400) e Medium (500).
- Etiqueta, @ e fonte da notícia: JetBrains Mono (500 e 700), caixa alta na etiqueta.

## Grade
- Margem de 96 px nos quatro lados; área útil de 888 px de largura.
- O perfil corta uns 34 px de cada lado na grade 3:4: nada importante perto da borda.
- Rodapé: @sigabitabit + logo pequeno no canto inferior DIREITO (testado contra a
  esquerda em `comparar-rodape/`; a direita deixa o texto alinhado à esquerda livre
  e funciona como assinatura). A fonte da notícia, quando houver, vai à esquerda.
- O @sigabitabit fica na linha de baixo do logo: a base das letras cai na mesma
  linha da fileira de baixo de quadradinhos (vale também para a fonte e para a
  assinatura do fechamento).

## Hierarquia
1. Etiqueta (mono, ciano, com um "bit" quadrado): a editoria, 2 a 3 palavras.
2. Título (Bricolage 800): até 3 linhas no conteúdo, até 4 na capa.
3. Texto (Inter): até 3 linhas.
4. Cartões ou nota: o que dá corpo à tela.

Marcação nos textos: `*palavra*` = verde neon; `[palavra]` = bloco ciano.
Use no máximo um destaque por tela.

## Tipos de tela (campo "tipo")
- `capa`: etiqueta, titulo, texto, imagem (opcional), credito. Sem foto, a capa
  é só texto e o logo aparece apenas no rodapé (nada de logo grande no topo).
  Com foto, ela entra como cartão dentro das margens, no alto (igual à tela de
  conteúdo), com o crédito no canto de baixo do cartão e o texto embaixo.
- `conteudo`: etiqueta, titulo, texto, itens, nota, imagem (opcional), fonte.
  Itens viram cartões com ícone: até 3 empilhados, 4 em grade 2x2.
  Item: `{"texto": "...", "sub": "...", "icone": "imagem"}`.
- `traduzindo`: termo + explicacao. A tela-assinatura da página: um jargão
  traduzido "em bom português". Use uma por carrossel quando houver termo difícil.
- `numero`: numero (até ~6 caracteres), titulo, texto, fonte. Fundo verde neon.
  Só com dado real e fonte citada.
- `citacao`: citacao (uma frase), autor, cargo.
- `fechamento`: titulo e itens (opcional; o padrão é salvar, mandar e seguir).
  Assinatura grande com o @ no lugar do rodapé.

Ícones disponíveis: imagem, video, audio, celular, alerta, check, lupa, cadeado,
chat, raio, texto, salvar, enviar, seguir, robo, dinheiro, bit.

Ordem sugerida (6 a 8 telas): capa, o que aconteceu, traduzindo, como funciona
(cartões), por que importa, atenção/limites, fechamento.

## Fotos
- Bancos com uso livre: Unsplash ou Pexels (sem crédito obrigatório, mas sempre
  damos crédito: "Foto: Nome / Unsplash").
- Escolher: foto real, sem marca d'água, sem logo de terceiros, sem rosto de
  pessoa famosa fora de contexto, retrato ou quadrada, com o assunto no meio.
- Nunca usar foto da matéria original nem imagem do Google Imagens.
- O gerador recorta sozinho; `"foco"` vai de 0 (topo) a 1 (base) e escolhe o
  pedaço vertical que fica.
- `"imagem": "PLACEHOLDER"` desenha o espaço "FOTO AQUI": serve só para estudo,
  nunca para postar. Sem foto, apague o campo "imagem": a capa fica só com texto.
- Canto da marca (só em fotos): a foto sempre entra como cartão dentro das
  margens. A quina de cima à direita do cartão é cortada em degraus e os 6
  quadradinhos do logo, girado 90° para a esquerda e nas cores dele, completam
  essa quina. É um detalhe pequeno e discreto (degrau de 48 px no post, 56 px no
  Short). Nunca na quina da tela inteira e nunca foto sangrando até a borda.
  O gerador faz isso sozinho. Escolha fotos com o assunto longe desse canto, ou
  ajuste o "foco".

## Shorts (1080x1920)
- Opções de capa em `previa/shorts/`, geradas por `python3 previa/shorts.py previa/shorts/`:
  A manchete (só texto), B foto em cartão com a quina do logo, C traduzindo.
- Capa padrão do Short: B, foto em cartão (escolha do Bernardo em 11/12). Quando
  não houver foto boa, use A, a manchete. C fica para dias com um termo difícil.
- O YouTube cobre a parte de baixo (título e canal) e a coluna da direita
  (botões). Texto entre y 220 e 1500, até 820 px de largura, e a assinatura
  (logo + @) fica à ESQUERDA, só nos Shorts.

## Prévia do feed
- `python3 previa/montar_feed.py previa/feed/ previa/perfil-feed.png` monta o perfil
  com as 9 capas cortadas em 3:4, como a grade do Instagram mostra. Serve para
  conferir se nada importante some no corte.

## Passo a passo para a rotina diária
1. Escrever o roteiro do dia em `posts/AAAA-MM-DD/roteiro.json` seguindo
   `exemplo/roteiro.json` (mesmos campos, `"rodape": "direita"`).
2. Foto: buscar no Unsplash ou no Pexels com 2 ou 3 termos em inglês sobre o
   assunto (ex. "smartphone photo", "ai chip"). Baixar a melhor (regras acima) para
   `posts/AAAA-MM-DD/foto.jpg`, pôr `"imagem": "foto.jpg"` e
   `"credito": "Foto: Nome / Unsplash"` na capa, e anotar nome, link e licença em
   `posts/AAAA-MM-DD/creditos.txt`. Se não der para baixar, apagar o campo
   "imagem" e seguir sem foto.
3. Gerar: `python3 /mnt/project-files/bit-a-bit/design-system/gerar.py posts/AAAA-MM-DD/roteiro.json posts/AAAA-MM-DD/`
4. Se o gerador avisar "longo demais", cortar palavras daquela tela ou dividir
   em duas, e gerar de novo.
5. Abrir cada tela-NN.png e conferir: texto inteiro, nada cortado, nenhum
   "FOTO AQUI", sem erro de português.
6. Entregar as telas, a legenda e as hashtags.
