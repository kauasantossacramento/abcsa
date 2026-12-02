from django.db import models
from django.urls import reverse

from apps.core.models import ICON_HELP, MD_HELP, Orderable


class Project(Orderable):
    AREAS = [
        ("educacao", "Educação"),
        ("saude", "Saúde"),
        ("gestao", "Gestão"),
        ("cultura", "Cultura"),
    ]
    name = models.CharField("nome", max_length=80, help_text="Ex.: Mais Ação")
    slug = models.SlugField("endereço (slug)", unique=True)
    area = models.CharField("área", max_length=15, choices=AREAS)
    tagline = models.CharField("frase de efeito", max_length=200)
    summary = models.TextField("resumo (cards)")
    body = models.TextField("apresentação completa", blank=True, help_text=MD_HELP)
    objective_title = models.CharField("objetivo · título", max_length=120, blank=True,
                                       default="Objetivo geral")
    objective = models.TextField("objetivo geral", blank=True, help_text=MD_HELP)
    impact = models.TextField("impacto esperado / conclusão", blank=True, help_text=MD_HELP)
    color = models.CharField("cor do projeto", max_length=7, default="#53B04B")
    icon = models.CharField("ícone", max_length=40, default="school", help_text=ICON_HELP)
    cover_image = models.ImageField("imagem de capa", upload_to="projects/", blank=True)
    card_image = models.ImageField("imagem do card", upload_to="projects/", blank=True)
    is_featured = models.BooleanField("destaque (carro-chefe)", default=False)
    is_published = models.BooleanField("publicado", default=True)

    class Meta(Orderable.Meta):
        verbose_name = "projeto"
        verbose_name_plural = "projetos"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("projects:detail", args=[self.slug])

    @property
    def programs(self):
        return [i for i in self.items.all() if i.kind == "programa"]

    @property
    def objectives(self):
        return [i for i in self.items.all() if i.kind == "objetivo"]

    @property
    def image(self):
        return self.card_image or self.cover_image


class ProjectItem(Orderable):
    KINDS = [("programa", "Programa / frente"), ("objetivo", "Objetivo específico")]
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="items")
    kind = models.CharField("tipo", max_length=10, choices=KINDS, default="programa")
    acronym = models.CharField("sigla", max_length=20, blank=True, help_text="Ex.: CTG")
    title = models.CharField("título", max_length=150)
    text = models.TextField("descrição", blank=True, help_text=MD_HELP)
    icon = models.CharField("ícone", max_length=40, blank=True, help_text=ICON_HELP)
    image = models.ImageField("imagem", upload_to="projects/items/", blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "programa / objetivo"
        verbose_name_plural = "programas e objetivos"

    def __str__(self):
        return self.title


class ProjectImage(Orderable):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField("imagem", upload_to="projects/gallery/")
    caption = models.CharField("legenda", max_length=150, blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "imagem da galeria"
        verbose_name_plural = "galeria"

    def __str__(self):
        return self.caption or f"Imagem {self.pk}"


class System(Orderable):
    name = models.CharField("nome", max_length=60)
    slug = models.SlugField("slug", unique=True)
    tagline = models.CharField("subtítulo", max_length=150)
    description = models.TextField("descrição", help_text=MD_HELP)
    url = models.URLField("endereço do sistema", blank=True)
    cta_label = models.CharField("texto do botão", max_length=40, default="Acessar")
    icon = models.CharField("ícone", max_length=40, default="devices", help_text=ICON_HELP)
    color = models.CharField("cor", max_length=7, default="#6D9AA8")

    class Meta(Orderable.Meta):
        verbose_name = "sistema digital"
        verbose_name_plural = "sistemas digitais"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("projects:systems") + f"#{self.slug}"
