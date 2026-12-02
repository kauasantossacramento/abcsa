from django.urls import path
from django.views.generic import RedirectView

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("institucional/", views.institutional, name="institutional"),
    path("governanca/", views.governance, name="governance"),
    path("contato/", views.contact, name="contact"),
    path("newsletter/", views.newsletter, name="newsletter"),
    path("p/<slug:slug>/", views.page, name="page"),
]

# Compatibilidade com os endereços do site WordPress anterior
LEGACY = {
    "projeto-mais-acao-2/": "/projetos/mais-acao/",
    "mais-saude/": "/projetos/mais-saude/",
    "mais-gestao/": "/projetos/mais-gestao/",
    "mais-cultura/": "/projetos/mais-cultura/",
    "documentacao/": "/transparencia/documentacao/",
    "geral/": "/transparencia/editais/?m=geral",
    "canapi-al/": "/transparencia/editais/?m=canapi",
    "maragogi-al/": "/transparencia/editais/?m=maragogi",
    "porto-real-do-colegio-al/": "/transparencia/editais/?m=porto-real-do-colegio",
    "porto-real-do-colegio-al-2/": "/transparencia/editais/?m=lagoa-da-canoa",
    "traipu-al/": "/transparencia/editais/?m=traipu",
    "terra-nova-ba/": "/transparencia/editais/?m=terra-nova",
}
urlpatterns += [path(old, RedirectView.as_view(url=new, permanent=True)) for old, new in LEGACY.items()]
