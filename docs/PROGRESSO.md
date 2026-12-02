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
