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
