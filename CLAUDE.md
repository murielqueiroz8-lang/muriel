# Memória do projeto

> Este repositório é **público**. Nunca coloque aqui dados pessoais, de estágio/empresa, tokens, senhas ou IDs de conta.

## O que existe aqui
- `index.html` + `assets/`: site de portfólio da Muriel Queiroz (não mexer sem ser pedido).
- `.claude/skills/video-motion/`: skill que gera vídeos animados (MP4 vertical, com som) a partir de um roteiro JSON. **Leia o `SKILL.md` dela antes de fazer qualquer vídeo.**
- `.claude/skills/video-motion/marcas/seres-hu/`: identidade do perfil de notícias @seres.hu (logo, cores, trilha, biblioteca de memes em `memes/memes.json`).
- `videos/AAAA-MM-DD/`: vídeo, capa, roteiro e legenda de cada dia.
- `produtos/fluxo-de-caixa-mei/`: planilha Fluxo de Caixa MEI. `gerar.py` recria os .xlsx; rode o `recalc.py` da skill xlsx e confira 0 erros de fórmula.
- Branch de desenvolvimento desta frente: `claude/new-session-qvgt8w`.

## Regras de trabalho
- Responda em **português do Brasil**. Trate por "você", sem presumir gênero.
- **Nunca** escreva token, senha ou chave em arquivo, commit ou chat. Credenciais só via `request_credential`.
- **Instagram @seres.hu:** só publique depois que a Muriel responder **"posta"**. **Autorização permanente (30/11/2026, até a Muriel revogar):** as rotinas publicam Reels, Stories e cards de notícia SOZINHAS, sem esperar "posta", mas só depois do checklist "Publicação automática com checagem de fontes e fake news" do `SKILL.md` (2+ fontes confiáveis ou oficial, checagem de fake news, fatos conferidos, sem rumor). Falhou algum item = não publica e avisa. Vale só para as rotinas de notícias; qualquer outro post continua exigindo "posta". Nunca apague nem edite posts já publicados.
- **Foco editorial: Brasil.** Pelo menos 2 das 3 notícias de cada Reels e a maioria dos Stories são do Brasil (ou com impacto direto nele).
- **Notícias:** comece por `scripts/noticias.py` e `scripts/ler.py` (feeds de g1, Folha, Estadão, CNN Brasil etc.), complemente com a web (nunca de memória), confirme em pelo menos 2 fontes, mostre fonte e data na tela, não invente citações, política com tom neutro, sem meme em assunto com vítimas (ver `SKILL.md`).
- **Fotos:** só de licença livre, com crédito na tela, via `scripts/imagem.py` (Wikimedia Commons / Agência Brasil). Nunca foto de site de notícia.
- **Memes:** só os da biblioteca ou originais de emoji; clipes sempre com crédito do criador; não baixar memes por conta própria.
- **Honestidade:** se não conseguiu ouvir/ver/testar algo (áudio, Excel real, celular), diga isso. Não prometa resultado de vendas ou de alcance.
- Antes de entregar um vídeo, extraia 6–8 quadros e confira texto cortado e datas.
- **Narração:** os vídeos do Seres HU saem com voz (sem música). Se o render mostrar "AVISO: não consegui gerar a voz", diga isso à Muriel ao entregar.

## Rotinas automáticas
- **Salvador e Bahia** (segunda a sábado): espaço fixo para o que acontece na cidade e no estado. Regras e fontes na seção "Salvador e Bahia" do `SKILL.md` (use `noticias.py --escopo bahia`). Horários: **cards** 9h21, 13h21 e 19h21; **Stories** 8h11, 12h11 e 18h11; **Reels** com entrega às 12h e 18h (1 das 3 notícias é baiana). Nesses horários o conteúdo é local em vez da editoria normal; sem assunto confirmado, siga a editoria normal. No domingo vale o Domingo da Política.
- **Fica ligado** (segunda a sábado; no domingo vale o Domingo da Política): série que desmente boatos e golpes **já checados por agências** e entrega a informação verdadeira. Regras na seção "Fica ligado" do `SKILL.md` (use `scripts/checagens.py`). Horários: **cards** das 10h21 e 17h21; **Reels** com entrega às 19h (execução das 18h41); **Story** das 15h11. Nesses horários, o conteúdo é "Fica ligado" em vez da editoria normal. Se não houver boato checado e relevante, siga a editoria normal.
- **Domingo da Política:** todo DOMINGO o dia inteiro (Reels, Stories e cards) é sobre política do Brasil, de forma didática e neutra: 1 tema por Reels, lista de temas por hora e regras na seção "Domingo da Política" do `SKILL.md`. Nesse dia essa regra **substitui** a de editoria/3 notícias dos prompts das rotinas; leia a seção antes de produzir. Nos outros dias, nada muda.
- Tarefa agendada **"Reels Seres HU"**: 1 Reels por hora, das 7h às 21h (roda no minuto 41 de cada hora, das 6h41 às 20h41, Brasília; ~15 por dia), cada um com 3 notícias, enviado para aprovação. Pasta `videos/AAAA-MM-DD-EEh/` com EE = hora de entrega.
- Tarefa agendada **"Plantão de Stories Seres HU"**: de hora em hora (7h11–21h11) gera 1 card de notícia (modelo `exemplos/story-plantao.json`) e envia para aprovação.
- Tarefa agendada **"Cards de notícias"**: 1 card por hora, das 8h às 21h (roda no minuto 21; 14 por dia), posts de imagem/carrossel 4:5 no mesmo estilo, com foto livre e crédito (modelo `exemplos/card-carrossel.json`), enviados para aprovação.
- Publicação: API do Instagram (token no ambiente, host `graph.facebook.com`; upload por `rupload.facebook.com`).

## Pendências conhecidas
- Trocar o token do Instagram (o antigo apareceu em chat).
- Escolher o estilo da trilha: funk (padrão), pop ou trap.
- Testar a planilha em Excel/Google Planilhas antes de vender.
- Mover produtos, memes e vídeos para um repositório **privado** (este é público).
