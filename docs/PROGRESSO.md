# Registro de progresso

## 02/12/2026 — Fase 0: Extração
- Acesso ao domínio abcsa.org.br liberado no ambiente; 18 páginas baixadas e analisadas.
- Criado `docs/ABCSA.md` com identidade, missão/visão/valores, governança, projetos, sistemas,
  presença territorial, transparência, estrutura do site e paleta extraída do logotipo.

## 02/12/2026 — Fase 1: Base Django e conteúdo
- Projeto `config/` + apps `core`, `projects`, `news`, `transparency`, `presentation`.
- Modelos cobrindo todas as áreas do site (singletons + inlines ordenáveis).
- `apps/core/geo.py`: projeção Mercator calibrada para posicionar cidades no SVG do Brasil
  (validação: Brasília cai dentro do DF, Maceió no litoral de AL).
- Comando `python manage.py seed_abcsa [--reset]` com o conteúdo real:
  15 notícias (texto completo + fotos), 29 documentos, 101 editais/avisos em 7 municípios,
  10 locais no mapa, 4 projetos, 3 sistemas, 11 membros da governança, 13 slides.
- 21 fotos do Unsplash selecionadas e otimizadas (`static/img/photos`, créditos em `docs/CREDITOS.md`).

## 02/12/2026 — Fase 2: Front-end público
- Design system próprio (`static/css/site.css`): paleta da marca via variáveis CSS (editáveis no
  admin), Fraunces (títulos) + Plus Jakarta Sans (texto), ícones Material Symbols.
- Animações (`static/js/site.js`): preloader com o símbolo, revelação de títulos palavra a palavra,
  fade/stagger no scroll (ScrollTrigger), clip-reveal e parallax de imagens, contadores animados,
  fitas SVG desenhadas, mapa com estados e pinos em sequência, marquee com skew por velocidade,
  botões magnéticos, tilt 3D em cards, smooth scroll (Lenis), header que se oculta ao rolar,
  barra de progresso. Respeita `prefers-reduced-motion`.
- Páginas: home, institucional, governança, projetos (lista + detalhe com programas, objetivos,
  galeria e mapa), sistemas, notícias (destaque, categorias, busca, paginação, detalhe com
  compartilhamento), transparência (visão geral, documentação em acordeão, editais por município
  com filtro por tipo), contato (formulário com honeypot), páginas livres por blocos.
- Menu com dropdowns e menu mobile em tela cheia; WhatsApp flutuante; newsletter no rodapé.
- URLs antigas do WordPress redirecionam (301).
- Revisão visual desktop (1440px) e mobile (390px) via Playwright; correções de contraste e overflow.

## 02/12/2026 — Fase 3: Painel administrativo + pré-visualização ao vivo
- django-unfold com a paleta da ABCSA, menu lateral organizado por área (Site, Atuação,
  Comunicação, Transparência, Apresentação, Acesso) e dashboard próprio com indicadores,
  atalhos, últimas notícias e mensagens.
- Todos os conteúdos editáveis: configurações (identidade, contatos, cores, endereços), menu,
  home (7 abas + cards), institucional/valores, governança, presença territorial (lat/long),
  indicadores, projetos (programas, objetivos, galeria), sistemas, notícias, transparência,
  documentos, editais, páginas livres por blocos e slides da apresentação.
- **Pré-visualização ao vivo** (`apps/core/admin_preview.py` + `static/admin/live-preview.js`):
  botão "Pré-visualizar" (ou Ctrl+Shift+P) abre painel lateral redimensionável com a página
  pública real renderizada a partir do formulário **não salvo** — inclusive inlines, novos itens
  e uploads. O fluxo de salvamento do admin roda dentro de uma transação que é desfeita após a
  renderização. Modos desktop/tablet/celular, atualização automática com debounce, preservação
  da rolagem, abertura em nova aba e exibição de erros de validação.
- Uploads feitos durante a pré-visualização vão para `media/_preview/` (limpeza automática).
- Testes automatizados da pré-visualização (alteração, inline, criação, erros, permissão,
  garantia de rollback) — todos passando.

## 02/12/2026 — Fase 4: Apresentação animada (`/apresentacao/`)
- Palco 16:9 (1920×1080) escalado a qualquer tela, com fundo animado (blobs, fitas, granulação)
  que muda de tema (escuro, claro, verde, imagem) a cada slide.
- 13 slides gerados a partir do `docs/ABCSA.md` e **editáveis no admin** (tipo, tema, textos,
  imagem, etapas, notas do apresentador, ordem, ativo): capa, frase de impacto, quem somos,
  missão e visão, valores, **mapa do Brasil**, indicadores, projetos, projeto carro-chefe,
  sistemas, modelo de atuação, governança e encerramento.
- **Mapa**: os 27 estados surgem em sequência, AL/BA/MG se preenchem com o gradiente da marca,
  a "câmera" (animação do `viewBox`) aproxima a região, siglas e pinos aparecem e um tour
  automático voa até cada cidade exibindo um card (tipo, área, destaque, instrumento, indicador).
  Pinos mantêm o tamanho durante o zoom. Dados vêm de *Presença territorial* no admin.
- Animações de entrada por elemento (palavras, fade-up, pop, clip, stagger, desenho de linha),
  contadores e anéis de progresso nos indicadores, ken-burns na imagem de fundo.
- Navegação: setas/espaço/PageUp-Down, roda do mouse, swipe, pontos laterais, Home/End;
  `P` autoplay com barra de progresso, `F` tela cheia, `O` visão geral, `N` notas.
  Link direto por slide (`?slide=<id>` ou `#slide-<id>`); a pré-visualização do admin abre no
  slide em edição. Dica de rotação no celular em modo retrato.

## 02/12/2026 — Fase 5: Qualidade e entrega
- 16 testes automatizados (`python manage.py test tests`): todas as páginas públicas,
  conteúdo, redirects legados, projeto despublicado, formulário de contato e honeypot,
  coordenadas do mapa, slides, pré-visualização (alteração, inline, criação, erros,
  permissão, slide) e todas as listagens do admin — todos passando.
- Modo produção validado: `DEBUG=0`, `collectstatic` com manifest + WhiteNoise, página 404
  própria, configurações HTTPS via `DJANGO_HTTPS=1`.
- Revisão visual final (desktop, mobile, admin e todos os slides) com ajustes de máscara do
  mapa, lista de locais e enquadramento do palco.
- README com instruções e capturas em `docs/screenshots/`.

### Próximos passos sugeridos
- Publicar em um servidor (ex.: Render, Railway ou VPS com Gunicorn + Nginx) com PostgreSQL.
- Subir os PDFs de LGPD e Compliance pelo painel (o site original não os disponibiliza por link).
- Substituir fotos do Unsplash por fotos reais dos projetos à medida que forem produzidas.
- Integrar envio de e-mail (SMTP) para notificar novas mensagens de contato.
