---
name: video-motion
description: Cria vídeos animados curtos (Reels, TikTok, Shorts, Stories) sem gravar nada — texto animado, janelas de sistema simuladas, listas, números, e um modo notícia com manchete, fatos, citação, enquete e letreiro — e entrega um MP4 pronto para postar, mais a capa e a legenda. Use quando a pessoa pedir um vídeo, reel, vídeo de notícia, resumo de notícias (política, famosos, mundo, games, filmes, música, esportes), vídeo animado, motion ou "um vídeo por dia" sobre qualquer tema.
---

# video-motion

Transforma um roteiro em JSON num MP4 vertical animado (1080x1920, 30 fps, H.264), renderizado quadro a quadro com Playwright + ffmpeg. Nada é gravado: tudo é HTML/CSS animado.

## Fluxo

1. **Entenda o pedido**: tema, público, objetivo (ensinar, vender, engajar) e @ da pessoa. Se faltar o tema, sugira 3 ideias e siga com a melhor.
2. **Escreva o roteiro** (`roteiro.json`) seguindo as regras abaixo. Mostre o texto das cenas em uma lista curta antes de renderizar só se a pessoa pediu para revisar; caso contrário, renderize direto.
3. **Renderize**:
   ```bash
   node <pasta-da-skill>/scripts/render.cjs roteiro.json video.mp4
   # opcional: --musica trilha.mp3   --capa 2.5   --html-only (só gera o HTML para pré-visualizar)
   ```
   Gera `video.mp4` e `video-capa.jpg`. Leva ~2 s de render por segundo de vídeo.
4. **Confira** extraindo 4–6 quadros (`ffmpeg -ss <seg> -i video.mp4 -frames:v 1 q.png`) e olhando se algum texto estourou ou ficou cortado. Ajuste o roteiro e renderize de novo se preciso.
5. **Entregue** o MP4 e a capa, mais uma **legenda para o post** (2–4 linhas, gancho + valor + CTA) e 5–8 hashtags do nicho.

Requisitos: `node`, `ffmpeg` e o pacote `playwright` com Chromium. Se faltar, instale (`npm i playwright && npx playwright install chromium`, e ffmpeg pelo gerenciador do sistema).

## Formato do roteiro

```json
{
  "formato": "9:16",                     // "9:16" (padrão), "4:5" ou "1:1"
  "marca": { "handle": "@perfil", "nome": "Nome", "logo": "logo.png" },
  "tema": { "fundo": "#0f2e28", "destaque": "#f2c46d", "botao": "#e0522d" },
  "cenas": [ ... ]
}
```

`tema` é opcional; as chaves aceitas são `fundo`, `fundo2`, `texto`, `suave`, `destaque`, `acento`, `cartao`, `cartaoTexto`, `botao`, `botaoTexto`, `fonte`. `logo` é um caminho relativo ao JSON. Em qualquer texto, `*palavra*` fica na cor de destaque. Toda cena aceita `duracao` (segundos) e `legenda` (faixa de legenda embaixo).

| type | campos | duração padrão | para quê |
|---|---|---|---|
| `hook` | `texto`, `etiqueta?`, `sub?` | 3 s | gancho de abertura, palavras surgem uma a uma |
| `texto` | `texto`, `sub?` | 3,2 s | frase de impacto / transição |
| `step` | `numero`, `titulo`, `janela{titulo, cabecalho, icone, item, sub, botao, concluido}` | 4,8 s | passo a passo com janela de sistema, cursor clicando e barra de progresso |
| `list` | `titulo`, `itens[]` | 1,6 + 0,7/item + 1 s | checklist com itens entrando em sequência |
| `stat` | `valor`, `prefixo?`, `sufixo?`, `de?`, `decimais?`, `antes?`, `texto` | 3,6 s | número grande com contagem animada |
| `cta` | `texto`, `botao?`, `sub?` | 3,8 s | encerramento com avatar, @ e botão "Seguir" pulsando |

### Modo notícia

Adicione `"estilo": "noticia"` (tema escuro de telejornal) e `"categoria"` (define a cor: `politica`, `famosos`, `mundo`, `games`, `filmes`, `series`, `musica`, `esportes`, `tecnologia`, `economia`, `brasil`, `entretenimento`). Opcional: `"ticker": ["outra notícia", "..."]` cria um letreiro passando no rodapé (`"tickerRotulo"` muda o rótulo "AGORA").

| type | campos | duração padrão | para quê |
|---|---|---|---|
| `manchete` | `texto`, `urgente?` (true ou texto do selo), `categoria?`, `icone?` (emoji), `imagem?`, `sub?`, `fonte`, `data` | ~4,6 s | abertura da notícia |
| `fatos` | `titulo?`, `itens[]` (texto ou `{icone, texto}`), `fonte?` | 1,4 + 0,9/item + 1,4 s | os pontos principais |
| `citacao` | `texto`, `autor`, `cargo?`, `imagem?`, `fonte`, `data?` | 5 s | declaração literal |
| `enquete` | `pergunta`, `opcoes[]` (até 3), `sub?` | 4,4 s | gerar comentários |

`fonte` e `data` aparecem na tela abaixo do conteúdo. Toda cena também aceita `categoria` própria (para resumos com várias editorias).

Exemplos completos: `exemplos/fechamento-do-mes.json` (educativo) e `exemplos/noticia-gta6.json` (notícia).

## Regras de roteiro (o que faz o vídeo reter)

- **Total de 15 a 30 s.** 4 a 7 cenas.
- **Comece com `hook`**: promessa concreta ou pergunta, até 9 palavras, com 1–3 palavras em `*destaque*`.
- **Termine com `cta`.**
- Textos curtos: `hook` ≤ 9 palavras, `item` da janela ≤ 24 caracteres (é monoespaçado e corta com "…"), itens de lista ≤ 32 caracteres, no máximo 4 itens.
- Números em `stat` devem ser reais ou claramente ilustrativos — não invente dados apresentados como fatos sobre terceiros.
- Escreva no idioma e no tom do perfil da pessoa; português do Brasil por padrão.

### Cenas criativas (use para deixar o vídeo vivo)

| type | campos | duração padrão | para quê |
|---|---|---|---|
| `vinheta` | `texto?`, `logo?` | 1,8 s | abertura com o logo da marca entrando sobre um globo girando + impacto sonoro |
| `capitulo` | `numero`, `total?`, `titulo?` | 1,4 s | divisória "1 de 3" gigante entre notícias |
| `local` | `lugar`, `bandeira` (emoji), `texto?` | 3,4 s | globo com pino caindo — onde a notícia aconteceu |
| `curiosidade` | `pergunta`, `texto`, `etiqueta?`, `fonte?` | 5,2 s | "Você sabia?" com o texto desfocado que se revela |

Recursos automáticos no modo notícia: transição com faixas coloridas cruzando a tela (com o logo), marca-texto animado nas `*palavras*`, emoji flutuando com onda, estrelas e globo girando no fundo, leve zoom contínuo. Controle com `"transicao": "wipe" | "fade"` e `"enfeites": false`.

### Narração (voz que explica as notícias)

No estilo `seres` a **música sintética sai e entra uma voz** (neural, pt-BR, "faber" do projeto Piper; dados CC0) lendo o essencial de cada cena. Efeitos sonoros continuam, mais baixos. `"voz": false` desliga; `"trilha": "funk"` (texto) traz a música de volta por baixo da voz.
- **O que a voz lê:** hook e texto (o texto), capitulo ("Notícia 1"), local ("Direto de X"), manchete (só o texto grande; `falaSub: true` lê a linha de apoio, `falaFonte: true` lê a fonte), fatos (os itens, um a um, e cada item **aparece quando é falado**), curiosidade (o texto), enquete (a pergunta + "Comente A, B ou C"), cta (o texto). Vinheta, meme e clipe ficam sem fala. Para mudar: `"fala": "texto"`, `"fala": ["trecho 1", "trecho 2"]` ou `"fala": false`.
- A cena **alarga sozinha** para caber na fala. Um Reels de 3 notícias fica em ~60 s e um Story em ~9 s; escreva textos curtos (manchete até ~18 palavras).
- Texto para fala: números, datas ("26/11/2026"), "R$" e "%" são lidos por extenso; evite siglas difíceis.
- Instalação automática na primeira vez: `scripts/narrar.py` baixa o modelo (67 MB, GitHub `k2-fsa/sherpa-onnx`) para `~/.cache/seres-voz` e instala o `sherpa-onnx==1.12.40` (a 2.x não funciona com as vozes Piper). Se falhar, o vídeo sai **sem voz** e o render avisa com "AVISO: não consegui gerar a voz".
- Limite honesto: é uma voz de computador de boa qualidade, não uma pessoa. Quem gerou não consegue ouvir; peça sempre a conferência da dona.

### Som

Todo vídeo sai com **trilha original sintetizada** (batida + acordes, sem direitos autorais) e **efeitos sincronizados** (swoosh nas transições, pop nas etiquetas, impacto nos capítulos, brilho nas revelações). A trilha abaixa sozinha quando entra um efeito.
- `"trilha": "funk" | "pop" | "trap"` → escolhe o estilo da música (padrão: `funk`, batida de baile leve com marimba; `pop` é animado em 4x4; `trap` tem 808 e sinos). O perfil @seres.hu usa o estilo definido em `marcas/seres-hu/marca.json` (`"trilha"`).
- `"trilha": false` → só os efeitos (ideal para a pessoa colocar um áudio em alta do Instagram por cima).
- `"som": false` → vídeo mudo.
- `--musica arquivo.mp3` → usa a música da pessoa no lugar da trilha, mantendo os efeitos.
- `"bpm": 104` → velocidade da trilha.

### Roteiro que prende (estrutura recomendada para notícias)

1. `vinheta` (marca) → 2. `hook` com promessa + motivo para ficar ("Fica até o fim: tem enquete 👀") → para cada notícia: `capitulo` → `local` (se for de outro lugar) ou direto `manchete` → `fatos` ou `citacao` → um `curiosidade` com um detalhe surpreendente **verificado** → (se o assunto for leve) um `meme` → `enquete` → `cta`.
- Ganchos em forma de pergunta ou contraste ("O que *todo mundo* está comentando hoje", "Isso *não* é o que parece") funcionam melhor que títulos neutros.
- Cada notícia: 10–15 s. Vídeo total: 30–60 s.
- A curiosidade precisa vir de fonte, como o resto — é o "momento uau", não invenção.

### Memes (humor)

Cena `clipe`: vídeo de meme da biblioteca, com o áudio original — `arquivo`, `inicio?` (s), `duracao?` (padrão 4), `credito`, `topo?`, `base?`, `audio?` (false para tirar o som), `volume?` (padrão 0.85). O catálogo dos clipes disponíveis, com tom e onde usar, está em `marcas/seres-hu/memes/memes.json`.

Cena `meme`: `imagem?` (arquivo do meme) ou `emoji` (meme original, sem imagem), `topo?`, `base?` (texto clássico branco com contorno preto), `som?` (`hit` impacto, `boing` mola, `fail` trombone triste, `tada` comemoração, `shine`), `credito?`, duração padrão 2,8 s.

Formatos de meme prontos (todos originais, feitos com emoji):
- `grafico` — "Coisas que mais falei essa semana": `titulo`, `itens[]` (`{texto, valor, cor?}`, o último costuma ter o maior `valor` e ser o assunto), `emoji?` (reação que aparece na pizza), `destaque?` (frase final), `som?`.
- `pov` — "POV: …": `texto`, `reacoes[]` (2–4 emojis que se sucedem, ex.: `["😴","😳","🤩"]`), `base?` (frase final).

**Como escolher o meme (siga sempre):**
- Use **1 ou 2 memes por vídeo**, curtos, só em momento leve: depois de um `fatos`/`curiosidade` ou logo antes da `enquete`. O meme **reage** à notícia ou ao assunto ("Eu quando…", "Todo mundo depois de…"); nunca zoa quem foi afetado.
- **Nunca** use meme em notícia de morte, crime, violência, desastre, doença, acidente, guerra, luto, abuso ou qualquer assunto com vítimas. Nesses vídeos, nenhum meme e nenhum som de humor.
- Em **política**: só humor sobre a situação ou o processo (prazo, burocracia, "ninguém entendeu"). Nada que ridicularize a aparência, a saúde ou a família de alguém, e nada que favoreça lado político.
- **Fonte dos memes**, em ordem de preferência: (1) a biblioteca da pessoa em `marcas/seres-hu/memes/` (leia `memes.json` e escolha pelo `tom` e `usar_em`; o caminho da imagem no roteiro é relativo ao JSON do roteiro, então aponte até a pasta `memes/`); (2) meme **original de emoji**, feito pela própria skill; (3) imagem de uso livre (ex.: Wikimedia Commons com licença que permita), com `credito` na tela.
- **Clipes de meme reais** (cena `clipe`): só use **os arquivos que a pessoa colocou na biblioteca** (`marcas/seres-hu/memes/`), sempre com `credito` do criador na tela, em trechos curtos de 3 a 6 s. O áudio original do clipe toca e a trilha some enquanto ele passa. Avise a pessoa, uma vez, que clipes com marca d'água do TikTok podem ter menos alcance no Instagram e que o áudio original pode ser silenciado se tiver direito autoral. **Não baixe nem copie memes da internet por conta própria**, nem use prints de redes sociais: têm dono, e muitos mostram pessoas comuns. Não use meme com foto de criança nem de pessoa comum identificável, nem com conteúdo discriminatório, sexual ou de ódio.
- O texto do meme tem no máximo ~6 palavras por linha, em português, e deve fazer sentido sem contexto.

### Plantão de Stories (1 notícia por card, de hora em hora)

Modelo: `exemplos/story-plantao.json` (uma única cena `manchete`, 6,5 s, sem barra de progresso e sem trilha). Regras:
- **1 notícia por Story**, confirmada em pelo menos 2 fontes, com `fonte` e `data` na tela e `"urgente": "PLANTÃO"`.
- Em tragédia, morte, crime ou desastre: **tire o selo** (`"urgente"` ausente), tom sóbrio, sem emoji de festa, sem meme.
- Sem legenda: Stories pela API não levam texto. Tudo precisa estar no card.
- **Foco no Brasil.** Para não repetir sem precisar de histórico, **alterne a editoria pela hora** (hora mod 6): 0 política do Brasil, 1 Brasil (cidades, segurança pública, saúde, educação, clima), 2 famosos e entretenimento (priorize brasileiros), 3 mundo só com impacto no Brasil (senão games/filmes/música), 4 curiosidades e coisas anormais (priorize o Brasil), 5 economia e esportes do Brasil.
- Publicação (testado até "FINISHED", sem publicar): `POST /17841466108447631/media` com `media_type=STORIES`, `upload_type=resumable` → enviar o mp4 ao `uri` → aguardar `status_code=FINISHED` → `media_publish`. Só depois da palavra "posta".

### Publicar no Instagram (o que aprendemos)

- **Preferido: `video_url`.** Faça commit e push do mp4 (repositório público), espere `https://raw.githubusercontent.com/murielqueiroz8-lang/muriel/<branch>/<caminho>.mp4` responder 200 e crie o contêiner com `video_url`. O Instagram baixa e processa sozinho (~1 min para 33 MB), sem limite de tempo da nossa parte. Testado até `FINISHED`.
- **Upload resumível (`rupload`)** trava no último pedaço enquanto o Instagram processa (18 a 32 s hoje) e aborta acima de ~32 s com `Request processing failed` (400). Arquivos até ~1 MB (Stories) costumam passar; Reels grandes falharam em todos os testes de 27/11. Use só como plano B, com até 3 tentativas (contêiner novo a cada uma) e consulte o status depois de uma falha.
- Os vídeos agora são codificados com `-crf 24 -maxrate 5M` (Reels de 51 s ≈ 13 MB; Story ≈ 1,4 MB).
- `user_tags` falha se o perfil marcado for privado ou o nome estiver errado; nesse caso publique sem a marcação.

### Pesquisa de notícias (use SEMPRE estas ferramentas primeiro)

A busca da web costuma trazer pouco conteúdo do dia, e `WebFetch` falha em vários sites. Os feeds de notícia, porém, abrem normalmente:
- `python3 .claude/skills/video-motion/scripts/noticias.py --horas 12 --min-veiculos 2` lista as notícias das últimas horas **agrupadas por assunto, com os veículos que deram cada uma** (g1, Folha, Estadão, CNN Brasil, Agência Brasil, Metrópoles, InfoMoney, Poder360, BBC Brasil). Opções: `--escopo brasil|mundo`, `--busca "dólar,chuva"`, `--top 30`, `--json`. Horários em UTC (Brasília = UTC-3).
- `python3 .claude/skills/video-motion/scripts/ler.py URL` lê o texto da matéria para conferir números, nomes e datas antes de escrever o roteiro.
- Uma notícia está **confirmada em 2 fontes** quando aparece com 2 ou mais veículos diferentes no grupo. Cite na tela **só veículos que estão no grupo** (ou que você leu com `ler.py`). Use `WebSearch` só para complementar (contexto, curiosidade, notícias do mundo que os feeds não cobrem).
- **Nunca desista de entregar.** Se só 2 notícias ficarem confirmadas, faça o Reels com 2 (`"3 notícias"` vira `"2 notícias"` no texto) e avise; só não entregue se não houver nem 2.

### Fotos com licença livre (só estas, sempre com crédito na tela)

Foto de site de notícia **tem dono**: nunca use, mesmo citando a fonte. Use só imagem de licença livre com `scripts/imagem.py`:
- `python3 .claude/skills/video-motion/scripts/imagem.py buscar "palácio do planalto"` lista fotos do Wikimedia Commons **já filtradas** (domínio público, CC0, CC BY, CC BY-SA; descarta NC, ND e "fair use"), com licença e autor.
- `python3 .claude/skills/video-motion/scripts/imagem.py baixar "palácio do planalto" --indice 3 --saida videos/<pasta>/foto.jpg` baixa e imprime o `creditoImagem` pronto.
- `python3 .../imagem.py agenciabrasil URL_DA_MATERIA --saida ...` pega a foto de uma matéria da Agência Brasil **só se** a página declarar Creative Commons e tiver o crédito do fotógrafo.
- Na cena `manchete`: `"imagem": "foto.jpg", "creditoImagem": "Foto: Senado Federal / CC BY 2.0 / Wikimedia Commons"`. O crédito aparece na tela com 📷. O caminho da imagem é relativo ao `roteiro.json`.
- **Quando usar:** notícia sobre lugar, prédio, instituição ou evento conhecido (Palácio do Planalto, Congresso, STF, Esplanada, estádios, cidades). Foto de político só para anúncio ou assunto neutro.
- **Quando NÃO usar:** pessoas envolvidas em prisão, crime, acidente, doença ou tragédia; pessoas comuns e crianças; qualquer foto cuja licença você não conseguiu confirmar; notícia de hoje de um fato específico (quase nunca existe foto livre). Se `buscar` não achar nada, o vídeo sai **sem foto**, só com o card e o emoji. Nunca invente crédito e nunca use foto de outro assunto só para "ilustrar".
- A foto deve combinar com a notícia (não use o Planalto para uma notícia que não é de lá).

### Cards de notícia (posts de imagem e carrossel no feed)

Mesmo estilo dos Reels, mas em imagens JPEG 1080x1350 (4:5). Modelo: `exemplos/card-carrossel.json` (3 slides: manchete com foto, fatos, chamada para seguir).
- No roteiro: `"formato": "4:5"`, `"voz": false`, `"som": false`, `"barraProgresso": false`, `"transicao": "fade"`, sem `ticker`. Cada **cena vira um slide**, na ordem. Use 3 a 4 slides (`manchete` com foto → `fatos` ou `curiosidade` → `cta`).
- Gerar: `node .claude/skills/video-motion/scripts/render.cjs videos/card-AAAA-MM-DD-HHhMM/roteiro.json videos/card-AAAA-MM-DD-HHhMM/card.mp4 --cards` → cria `card-card01.jpg`, `card-card02.jpg`… (o `.mp4` do comando não é criado). **O Instagram só aceita JPEG** em posts de imagem.
- **Foto livre com crédito** é o ponto do card: escolha, entre as notícias confirmadas, as que têm foto livre adequada (lugar, prédio, instituição, evento) com `imagem.py`. Sem foto adequada, o card sai com o emoji e a rotina avisa.
- Legenda: gancho, 1 linha por ponto, "Arrasta pro lado ➡️", hashtags e **os créditos das fotos** ("Foto: Autor / licença / Wikimedia Commons") no final, além do crédito na imagem.
- **Publicar (precisa de link público das imagens, então só com o repositório público):** para cada slide `POST /17841466108447631/media` com `image_url=<URL raw da imagem>` e `is_carousel_item=true`; depois `POST /media` com `media_type=CAROUSEL`, `children=id1,id2,id3` e `caption`; aguardar `status_code=FINISHED` e `media_publish`. Post de uma imagem só: `image_url` + `caption` direto. Testado até `FINISHED` (sem publicar). Se o link responder 404 (repositório privado), não dá para publicar sozinho: entregue os JPEGs e a legenda para a Muriel postar à mão.

### Foco editorial: Brasil

Pelo menos **2 das 3 notícias de cada Reels** são do Brasil ou têm impacto direto nele (política, economia, cidades, segurança pública, saúde, educação, cultura, esportes, famosos brasileiros); a terceira pode ser mundo, games, filmes, música ou curiosidade. Nos Stories, a maioria das horas também é de Brasil. Priorize g1, Agência Brasil, CNN Brasil, Folha, Estadão, UOL, Poder360 e Metrópoles; na cena `local` use `"bandeira": "🇧🇷"` e a cidade/estado. O estilo e o tom não mudam.

### Marcas salvas

`marcas/<nome>/marca.json` guarda a identidade de um perfil (estilo, @, nome, logo, CTA e editorias). Ao fazer vídeo para um perfil salvo, copie desses campos para o roteiro; `marca.logo` é relativo ao JSON do roteiro, então use o caminho até `marcas/<nome>/logo.png`.

- **`seres-hu`** (@seres.hu, Muriel Queiroz, perfil de notícias, curiosidades, coisas anormais e política): use `"estilo": "seres"`. Ele usa fundo claro lilás, manchete dentro de bloco roxo com cantoneiras azuis, etiquetas retas em itálico e cabeçalho com logo + "MURIEL QUEIROZ". Todas as editorias ficam no roxo da marca. Use `"fake": true` na `manchete` para o selo ✕ vermelho de **Fake News** (desmentidos), e no `cta` o `rodape: "SE VOCÊ GOSTOU DO CONTEÚDO"` (mostra os ícones de curtir/comentar/enviar/salvar). A etiqueta do `hook` costuma ser "notícia do dia · DD/MM".

## Regras para vídeos de notícia (obrigatórias)

- **Pesquise antes de escrever**: use a busca na web para encontrar a notícia e confirme os fatos principais em **pelo menos 2 fontes** confiáveis. Nunca escreva notícia "de memória" — o conhecimento do modelo fica desatualizado.
- **Fonte e data na tela** em `manchete` e `fatos`. Se as fontes divergem (datas, números), use o dado confirmado ou diga "segundo X".
- **Nada inventado**: `citacao` só com frase literal publicada por um veículo, com autor correto. Não crie números, declarações ou detalhes para "completar" a história.
- **Boato não é fato**: fofoca de famosos sem confirmação não vira manchete; se for relevante, deixe explícito ("segundo o jornal X, sem confirmação de…").
- **Política com neutralidade**: relate o fato e as posições dos lados envolvidos, sem adjetivos opinativos nem chamadas enganosas; não faça vídeos sobre eleições que possam confundir sobre datas, locais ou regras de votação.
- **Sem imitar veículos reais**: não use nome, logo ou vinheta de emissoras e jornais como se o vídeo fosse deles. A marca é a do perfil da pessoa.
- **Imagens**: use `imagem` só com arquivos que a pessoa forneceu ou tem direito de usar. Sem foto, use `icone` (emoji). Não baixe fotos de famosos da internet.
- Tragédias, mortes e crimes: tom sóbrio, sem selo piscando nem emoji, sem detalhes gráficos, e com a legenda do post respeitosa.
- Entregue junto da legenda do post as URLs das fontes usadas.

## Um vídeo por dia

Para notícias diárias: a cada execução, busque as notícias do dia nas editorias pedidas, escolha 1 principal (ou monte um resumo "3 notícias de hoje" com uma `manchete` por notícia e categorias diferentes) e use as demais no `ticker`.

Para conteúdo educativo, mantenha um arquivo `pautas.md` com a lista de temas e marque os já usados. A cada execução: pegue o próximo tema, escreva o roteiro, renderize, salve em `videos/AAAA-MM-DD/` (mp4, capa, legenda.txt) e marque a pauta. Postar automaticamente exige uma conta Instagram Profissional conectada à API do Meta (Graph API, com token); sem isso, entregue os arquivos prontos para upload manual.

## Domingo da Política (todo domingo, o dia inteiro)
Aos DOMINGOS (confira com `TZ=America/Sao_Paulo date +%u` = 7) o perfil vira o "Domingo da Política": explica a política do Brasil de forma simples e neutra. Estas regras **substituem** as de editoria/3 notícias do prompt da rotina, nesse dia. Nos outros dias, nada muda.

**Regras gerais:** tom neutro e didático; só fatos, números oficiais e posições declaradas; sem opinião, sem torcida, sem ironia com partido ou político; sem meme; sem foto de pessoas (só prédios e instituições). Confirme números e regras em 2 fontes, de preferência oficiais (Agência Senado, Agência Câmara, STF, Planalto, TSE, gov.br) mais um veículo (g1, Folha, Estadão, CNN Brasil, Agência Brasil). Se não conseguir confirmar um número, não use. Se houver mudança recente na regra, diga a data. Fotos: `imagem.py buscar "Congresso Nacional"`, "Palácio do Planalto", "Supremo Tribunal Federal", "Palácio do Itamaraty" etc. (Wikimedia/Agência Brasil), com crédito na tela.

**Reels (1 por hora): UM tema por vídeo**, não 3 notícias. Estrutura: vinheta ("Domingo da Política · DD/MM · EEh") → hook em pergunta ("Você sabe como uma lei nasce?") → 3 capítulos curtos (capitulo + manchete/fatos) que explicam o tema em passos → curiosidade verificada → enquete simples (ex.: "Qual tema você quer ver na semana?") → cta. Entre 50 e 70 s com narração. No título/legenda use "Domingo da Política" e #politica #brasil #explica. Tema pela hora de entrega EE:
- 07 Os 3 Poderes: quem faz o quê
- 08 Como uma lei nasce (do projeto à sanção)
- 09 O que é PEC e por que é mais difícil aprovar
- 10 Medida provisória: o que é e quanto tempo vale
- 11 O que faz o STF e como entram os ministros
- 12 Para onde vai o dinheiro: o Orçamento da União
- 13 Deputado x senador: quantos são, mandato, o que fazem
- 14 Como funciona uma eleição (turnos, urna, proporcional x majoritário)
- 15 Emendas parlamentares: o que são
- 16 CPI: o que é e como se abre
- 17 Impeachment: como funciona o processo
- 18 O presidente e os ministérios: o que cada um decide
- 19 Estados e municípios: governador, prefeito e câmara de vereadores
- 20 Como acompanhar o que seu deputado faz (sites oficiais)
- 21 Resumo da semana política (até 3 notícias confirmadas, tom neutro, com fonte e data)
Se o tema já foi feito (leia os roteiros de hoje), siga para o próximo da lista; se acabar, escolha outro tema de civismo (ex.: Constituição, partidos, voto obrigatório, Tribunal de Contas).

**Stories (de hora em hora):** só política do dia (Congresso, Planalto, STF, TSE, eleições, economia política), com 2 ou mais veículos, tom neutro. Se não houver notícia política nova, faça um Story "Você sabia?" de civismo (1 fato verificado do tema do Reels da hora).

**Cards (carrossel):** "Política sem juridiquês": 4 slides que explicam um termo ou processo (ex.: o que é PEC, quórum, quem pode propor lei, foro privilegiado, voto em branco x nulo), com foto livre de instituição no slide 1, passo a passo nos slides 2-3 e cta. Não repita tema de card ou Reels do dia.

## Publicação automática com checagem de fontes e fake news (autorizada pela Muriel em 30/11/2026, vale até ela revogar)
A Muriel autorizou as rotinas a PUBLICAR SOZINHAS Reels, Stories e cards de notícia, sem esperar "posta", **desde que o conteúdo passe por esta checagem**. Se qualquer item falhar, NÃO publique: troque a notícia por outra que passe; se não houver, deixe o conteúdo para aprovação e avise. Dúvida = não publica.

**Checklist (faça e registre em 1 linha por notícia no `legenda.txt`, bloco "Fontes (não postar)"):**
1. **Fonte confiável:** a notícia aparece em 2 ou mais veículos profissionais diferentes (g1, Folha, Estadão, CNN Brasil, Agência Brasil, Poder360, InfoMoney, Metrópoles, BBC, Reuters, AP etc.) OU vem de fonte oficial (gov.br, Planalto, Câmara, Senado, STF, TSE, Inmet, FAB, órgão do governo, nota oficial do clube/empresa). Você LEU as matérias (`ler.py`), não só o título.
2. **Nada de fonte fraca:** não use rede social, print, "viralizou", "segundo internautas", blog, site desconhecido, fonte anônima única ou notícia sem data. Rumor de famoso, "teria", "supostamente" sem confirmação oficial: não use.
3. **Checagem de fake news:** busque o assunto com "é falso", "boato", "fake", "checagem" (Lupa, Aos Fatos, g1 Fato ou Fake, Estadão Verifica, Comprova). Se houver checagem apontando falsidade ou distorção, NÃO publique (ou publique só o desmentido, com "fake": true e a fonte da checagem).
4. **Fatos batem:** números, nomes, cargos, datas e locais iguais nas fontes. Se as fontes divergem, use só o que é consenso e diga "segundo X". Citação só se estiver no texto da fonte, entre aspas e com autor.
5. **Atualidade:** a notícia é recente e a data na tela é a real. Não republique como novo algo antigo.
6. **Temas sensíveis** (morte, crime, prisão, acidente, saúde, eleição, acusação a pessoa): exigem 3 veículos ou fonte oficial; tom sóbrio; sem foto de pessoas; sem meme; sem afirmar culpa antes de decisão judicial ("é suspeito", "foi preso", "é investigado").
7. **Política:** tom neutro; só fatos e posições declaradas, com o autor da declaração; sem adjetivo de opinião; ouça os dois lados quando houver.
8. **Foto e áudio:** foto só livre com crédito; a voz foi gerada (se saiu "AVISO: não consegui gerar a voz", NÃO publique); quadros conferidos sem texto cortado.
9. **Não repetir:** sem post com a mesma notícia ou legenda nas últimas horas.
10. **Sem texto de opinião sua:** você não opina, não conclui, não generaliza além das fontes.

Depois de publicar, envie à Muriel o permalink e as fontes de cada notícia. Se publicou por esta autorização, diga "publicado automaticamente". Nunca apague nem edite posts publicados. Limite: a API aceita 100 publicações por 24 h; se passar de 80, pare e avise.

## (DESATIVADO em 10/12/2026 — voltou o estilo clássico) Reels: abertura e ritmo novos (revisão de 02/12/2026)
> A Muriel pediu para **voltar ao estilo anterior dos Reels**. A estrutura abaixo (abertura direta, sem vinheta/hook/capítulo/enquete, 40-50 s) NÃO deve mais ser usada nos Reels. As correções de layout e de voz continuam valendo. Use "Reels: estilo clássico" mais abaixo.
- **Abertura:** o Reels começa na manchete da notícia mais forte, já inteira no quadro 0 (use `"aberturaPronta": true` no roteiro). Sem vinheta, sem hook separado, sem capítulo gigante.
- **Estrutura:** manchete 1/3 → fatos (até 2 itens curtos, ou a curiosidade) → manchete 2/3 → fatos → manchete 3/3 → fatos → cta. Use `"contador": "1/3"` na manchete (etiqueta discreta). Sem cenas `capitulo`, `local`, `enquete` e sem `ticker` (a faixa rolando compete com a voz; o render já a ignora quando há voz, a menos que `"tickerComVoz": true`).
- **Duração-alvo: 40 a 50 s** (teste de 2 notícias deu 29 s). Manchetes de até 14 palavras.
- **Etiqueta e bloco roxo na mesma altura em todas as peças** (feito no render para o estilo `seres`: o visual, foto ou emoji, ocupa sempre uma caixa de altura fixa; assim o conjunto do feed fica uniforme).
- **Cabeçalho:** no estilo `seres` o render mostra **Seres HU** (e não "Muriel Queiroz") ao lado do @.
- **Legenda:** a primeira linha é o fato mais forte (não pergunta enigmática).
- **Telas de "fatos" (Reels/Stories 9:16, estilo `seres`):** herdam o visual (foto ou emoji) da manchete anterior e usam a mesma caixa e a mesma altura, então a tela não fica meio vazia. Para desligar numa cena: `"semVisual": true`; para trocar o emoji: `"icone": "🏭"` na própria cena `fatos`.
- **Chamada final (`cta` do marca.json):** o subtítulo agora é "Brasil · Política · Economia · Mundo" (igual à bio).

## Fica ligado (série de checagem de boatos)
Série do @seres.hu que **desmente boatos e golpes que já foram checados por agências de checagem** e entrega a **informação verdadeira**. A etiqueta da cena é `"categoria": "Fica ligado"` e a manchete leva `"fake": true` (selo ✕).

**Como achar o assunto:** `python3 .claude/skills/video-motion/scripts/checagens.py --horas 72` (g1 Fato ou Fake, Lupa, Aos Fatos, Projeto Comprova e Boatos.org). Escolha um boato que circula **agora**, com impacto no dia a dia (golpe, saúde, dinheiro, direitos, política com fatos), e leia a checagem **inteira** com `ler.py`.

**Regras de segurança (valem mais que o resto):**
1. **Só desminta o que uma agência de checagem já checou.** Nunca declare algo falso por conta própria. Cite na tela: "Checagem: <agência>" e a data.
2. **A informação verdadeira precisa de base:** o próprio texto da checagem (com fonte oficial citada nele) ou uma fonte oficial/outro veículo. Se não conseguir, não faça.
3. **Verdade antes do boato.** Não reproduza a imagem, o vídeo ou o print do boato (não ajude a espalhar). Descreva a alegação em uma frase curta, com o selo "falso/enganoso/golpe", e dê mais destaque à informação correta.
4. **Use o veredito da agência** (falso, enganoso, golpe, sem contexto, verdadeiro) sem endurecer nem suavizar. Se for "verdadeiro", faça "É verdade que…".
5. **Sem acusar pessoas.** Não cite perfis, influenciadores ou pessoas comuns como autores do boato. Sem foto de pessoas. Em golpe, dê a orientação de segurança (não clicar, não passar dados, denunciar).
6. **Equilíbrio político:** alterne os lados; escolha pelo alcance e pelo impacto, não pelo partido. Tom neutro.
7. **Passa no checklist de publicação automática** (2 fontes: a checagem + oficial/outro veículo; nada de rumor; sem repetir tema).

**Formatos:**
- **Card (4:5):** slide 1 manchete "É *falso* que …" + sub com o veredito curto; slide 2 `fatos` "O que é *verdade*:" (2 a 3 itens); slide 3 cta. Fonte na tela: "<agência> (checagem)".
- **Reels (9:16, 25 a 40 s):** `aberturaPronta`, manchete "É *falso* que …" → fatos "O que é *verdade*" → cta. Sem ticker.
- **Story:** uma manchete com `fake: true` e o fato verdadeiro na linha `sub`.
- **Legenda:** 1ª linha "🚨 FICA LIGADO: …", ❌ o que o boato diz / ✅ o que é verdade, orientação, chamada para marcar quem costuma cair e #ficaligado #fakenews #checagem. Crédito da agência no final.

## Salvador e Bahia (espaço fixo na programação)
A Muriel é de Salvador: o perfil reserva espaços diários para o que acontece em **Salvador e na Bahia**. A etiqueta da cena é `"categoria": "Salvador"` (ou `"Bahia"` fora da capital) com `"icone": "📍"` ou um emoji do assunto. Na legenda, a 1ª linha começa com "📍 Salvador:" ou "📍 Bahia:" e as hashtags incluem #salvador #bahia.

**Como achar:** `python3 .claude/skills/video-motion/scripts/noticias.py --escopo bahia --horas 24 --min-veiculos 2 --top 20` (A Tarde, mais busca de notícias de vários veículos baianos). Leia as matérias com `ler.py`. Confirme com **2 veículos**, sendo **pelo menos um confiável**: g1 (Bahia), Rede Bahia/Globo, Correio, A Tarde, Bahia Notícias, Metro1, Aratu On, Agência Brasil, Folha, Estadão, CNN Brasil, Metrópoles, ou **fonte oficial** (Prefeitura de Salvador, Governo da Bahia/Secom, SSP-BA, Sesab, Defesa Civil/Codesal, Transalvador, Inmet, órgãos federais). Sites que só republicam texto (n1n, fatopaulista, portais desconhecidos) não valem como confirmação. O agrupamento pode juntar matérias parecidas mas diferentes: confira que os dois veículos falam do MESMO fato.

**O que entra (serviço e vida na cidade):** trânsito e obras, chuva e alertas da Defesa Civil, vagas e cursos gratuitos, saúde e vacinação, educação (UFBA, Uneb, Enem), transporte (ônibus, metrô, ferry-boat), cultura e agenda (shows, festas populares, Carnaval), esportes (Bahia, Vitória, atletas baianos), turismo, economia local, decisões da Prefeitura e do Governo. Prefira o que ajuda quem mora ou visita a cidade.

**Cuidados:** segurança pública e mortes: tom sóbrio, sem selo, sem meme, **sem foto de pessoas**, sem nomes de vítimas ou suspeitos não confirmados oficialmente, sem imagens violentas; use "suspeito", "investigado", "foi preso" conforme a fonte. Política local com tom neutro e os dois lados. Nada de rumor de bairro ou de grupo de rede social.

**Fotos livres (Wikimedia, com crédito):** pontos conhecidos de Salvador funcionam bem para ilustrar: Pelourinho, Elevador Lacerda, Farol da Barra, Arena Fonte Nova, Dique do Tororó, Mercado Modelo, Igreja do Bonfim, Cidade Baixa. Use `imagem.py buscar "Elevador Lacerda"`. Foto só do lugar, nunca de pessoas.

**Onde entra na programação (segunda a sábado):**
- **Cards:** 9h21, 13h21 e 19h21 (1 assunto local por card).
- **Stories:** 8h11, 12h11 e 18h11.
- **Reels:** com entrega às 12h e às 18h (execuções das 11h41 e 17h41): **1 das 3 notícias é de Salvador/Bahia** (o Reels continua com pelo menos 2 notícias do Brasil; a baiana conta como Brasil).
- Se não houver assunto baiano confirmado, siga a editoria normal.


## Reels: estilo clássico (volta em 10/12/2026, pedido da Muriel)
Estrutura dos Reels de "3 notícias" (a que estava em uso até 02/12): **vinheta** ("notícia do dia · DD/MM · EEh") → **hook** em pergunta/contraste, com o selo "3 notícias em 1 minuto" e "Fica até o fim: tem enquete 👀" → para cada notícia: **capitulo** (N de 3) → **local** (se houver lugar específico; Brasil com 🇧🇷 e cidade/estado) → **manchete** (fonte + data) → **fatos** ou **curiosidade** (até 3 itens) → (se for leve, um meme da biblioteca ou original de emoji) → **enquete** com as 3 notícias → **cta**. Com **faixa de letreiro** (`"ticker"` com 1 a 2 notícias do dia, preferindo o Brasil) e `"tickerComVoz": true` (sem isso o render esconde a faixa quando há voz). **Sem** `aberturaPronta` e sem `contador`. Duração: **60 a 70 s** com a narração. A capa é a do render (fim da primeira cena) e o `thumb_offset` da publicação acompanha. Legenda: gancho em pergunta, 1 linha por notícia, chamada para comentar A/B/C.
Quando o assunto for do espaço "Fica ligado", "Salvador e Bahia" ou do "Domingo da Política", vale a regra daquela seção para a escolha do tema; o formato do vídeo continua o clássico.
