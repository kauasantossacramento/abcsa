# Plano de desenvolvimento — novo site ABCSA

> Fonte de conteúdo: [`docs/ABCSA.md`](ABCSA.md) (extraído de abcsa.org.br).
> Registro de avanços: [`docs/PROGRESSO.md`](PROGRESSO.md).

## Objetivo
Reconstruir o site da ABCSA em **Django**, com o mesmo conteúdo, visual moderno e elegante,
animações consistentes, **painel administrativo completo com pré-visualização ao vivo** e uma
**apresentação comercial animada** com o mapa do Brasil.

## Stack
| Camada | Tecnologia |
|---|---|
| Backend | Django 6 · SQLite (troca simples para PostgreSQL) |
| Admin | django-unfold (tema moderno) + mixin próprio de pré-visualização transacional |
| Conteúdo | Markdown (python-markdown) sanitizado com nh3 |
| Front-end | HTML semântico + CSS próprio (tokens de cor da marca) |
| Animações | GSAP 3 + ScrollTrigger + SplitText, Lenis (smooth scroll) — vendorizados |
| Fontes | Plus Jakarta Sans + Fraunces (variáveis, self-hosted), Material Symbols |
| Mapa | SVG dos estados (@svg-maps/brazil, CC BY 4.0) + projeção Mercator calibrada (`apps/core/geo.py`) |
| Estáticos | WhiteNoise |
| Imagens | Unsplash (licença Unsplash) + fotos reais das notícias da ABCSA |

## Arquitetura (apps)
- `core` — configurações gerais (singleton), menu, home, institucional/governança, indicadores,
  presença territorial, páginas livres por blocos, contato e newsletter, preview do admin.
- `projects` — projetos "Mais" (programas, objetivos, galeria) e sistemas digitais.
- `news` — notícias e categorias.
- `transparency` — página de transparência, documentos por grupo, editais por município.
- `presentation` — apresentação animada (slides editáveis por tipo) com mapa do Brasil.

## Fases
- [x] **Fase 0** — Extração do site e documento `docs/ABCSA.md`.
- [x] **Fase 1** — Scaffold Django, modelos, migrações, comando `seed_abcsa` com todo o conteúdo
      (15 notícias, 29 documentos, 101 editais, 10 locais, 4 projetos, 3 sistemas, 11 membros).
- [x] **Fase 2** — Front-end público: layout base, home, institucional, governança, projetos,
      sistemas, notícias, transparência, contato, páginas livres; animações GSAP.
- [x] **Fase 3** — Admin Unfold: todos os modelos editáveis, abas, inlines ordenáveis, dashboard
      e **pré-visualização ao vivo** lado a lado (iframe) para qualquer conteúdo.
- [x] **Fase 4** — Apresentação `/apresentacao/`: slides animados, mapa do Brasil com estados e
      cidades, navegação por teclado/toque, tela cheia, autoplay, notas.
- [ ] **Fase 5** — Testes automatizados, revisão visual (desktop/mobile), documentação final.

## Decisões
- **Singletons** (Configurações, Home, Institucional, Transparência, Apresentação) — o admin abre
  direto no formulário de edição.
- **Preview transacional**: o formulário (com inlines) é salvo dentro de uma transação, a view
  pública real renderiza o HTML e a transação é desfeita. Resultado fiel ao site, sem duplicar
  templates.
- **URLs antigas do WordPress** redirecionam (301) para as novas.
