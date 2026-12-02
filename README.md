# ABCSA — novo site institucional (Django)

Reconstrução moderna do site da **Associação Brasileira de Consciência Socioambiental**
(abcsa.org.br), com painel administrativo completo, pré-visualização ao vivo e uma
apresentação comercial animada com o mapa do Brasil.

![Home](docs/screenshots/01-home.jpg)

## Destaques
- **Site público** animado (GSAP + ScrollTrigger + Lenis), responsivo, com todo o conteúdo do
  site original: institucional, governança, projetos Mais Ação/Saúde/Gestão/Cultura, sistemas,
  notícias, transparência (documentos e editais por município) e contato.
- **Painel administrativo** (django-unfold) para editar *qualquer* área: textos, imagens,
  cores da marca, menu, indicadores, mapa, notícias, documentos, editais e slides.
- **Pré-visualização ao vivo**: em qualquer formulário, o botão *Pré-visualizar*
  (Ctrl+Shift+P) mostra a página real com as alterações ainda não salvas, em desktop, tablet
  ou celular.
- **Apresentação animada** em `/apresentacao/`: 13 slides editáveis com mapa do Brasil, zoom
  e tour pelas cidades atendidas, indicadores e projetos.

| Pré-visualização no admin | Apresentação — mapa |
|---|---|
| ![Admin](docs/screenshots/03-admin-preview.jpg) | ![Mapa](docs/screenshots/05-apresentacao-mapa.jpg) |

## Como rodar
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_abcsa          # conteúdo extraído do site atual
python manage.py createsuperuser
python manage.py runserver
```
- Site: http://127.0.0.1:8000/ · Apresentação: http://127.0.0.1:8000/apresentacao/
- Painel: http://127.0.0.1:8000/admin/

`python manage.py seed_abcsa --reset` recria todo o conteúdo do zero.

## Testes
```bash
python manage.py test tests
```

## Produção
Variáveis: `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`,
`DJANGO_CSRF_TRUSTED_ORIGINS`, `DJANGO_HTTPS=1` (cookies seguros, HSTS, redirect).
Rode `python manage.py collectstatic`; os estáticos são servidos pelo WhiteNoise.
Para mídia em produção, sirva `media/` pelo servidor web (ou `DJANGO_SERVE_MEDIA=1`).

## Documentação
- [`docs/ABCSA.md`](docs/ABCSA.md) — o que é a ABCSA (conteúdo extraído do site).
- [`docs/PLANO.md`](docs/PLANO.md) — plano de desenvolvimento e decisões.
- [`docs/PROGRESSO.md`](docs/PROGRESSO.md) — registro de avanços por fase.
- [`docs/CREDITOS.md`](docs/CREDITOS.md) — imagens e bibliotecas.

## Estrutura
```
config/            configurações e URLs
apps/core/         configurações gerais, home, institucional, governança, mapa, contato,
                   páginas por blocos, pré-visualização do admin, seed
apps/projects/     projetos e sistemas
apps/news/         notícias
apps/transparency/ transparência, documentos e editais
apps/presentation/ apresentação animada
templates/  static/  tests/  docs/
```
