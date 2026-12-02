from django.db import models
from django.urls import reverse

from apps.core.models import ICON_HELP, MD_HELP, Orderable, SingletonModel, UF_CHOICES


class TransparencyPage(SingletonModel):
    title = models.CharField("título", max_length=120, default="Transparência")
    intro = models.TextField("introdução", blank=True, help_text=MD_HELP)
    lgpd_title = models.CharField("LGPD · título", max_length=80, default="LGPD")
    lgpd_text = models.TextField("LGPD · texto", blank=True)
    lgpd_file = models.FileField("LGPD · arquivo", upload_to="transparency/", blank=True)
    lgpd_url = models.URLField("LGPD · link externo", blank=True)
    compliance_title = models.CharField("Compliance · título", max_length=80, default="Compliance")
    compliance_text = models.TextField("Compliance · texto", blank=True)
    compliance_file = models.FileField("Compliance · arquivo", upload_to="transparency/", blank=True)
    compliance_url = models.URLField("Compliance · link externo", blank=True)
    notices_intro = models.TextField("editais · introdução", blank=True)

    class Meta:
        verbose_name = "página de transparência"
        verbose_name_plural = "página de transparência"

    def __str__(self):
        return "Página de transparência"

    def get_absolute_url(self):
        return reverse("transparency:index")


class DocumentGroup(Orderable):
    name = models.CharField("nome", max_length=80)
    icon = models.CharField("ícone", max_length=40, default="folder", help_text=ICON_HELP)

    class Meta(Orderable.Meta):
        verbose_name = "grupo de documentos"
        verbose_name_plural = "grupos de documentos"

    def __str__(self):
        return self.name


class Document(Orderable):
    group = models.ForeignKey(DocumentGroup, on_delete=models.CASCADE, related_name="documents",
                              verbose_name="grupo")
    title = models.CharField("título", max_length=200)
    file = models.FileField("arquivo", upload_to="documents/", blank=True)
    url = models.URLField("link externo", max_length=400, blank=True)
    date = models.DateField("data", null=True, blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "documento"
        verbose_name_plural = "documentos"

    def __str__(self):
        return self.title

    @property
    def href(self):
        return self.file.url if self.file else self.url

    def get_absolute_url(self):
        return reverse("transparency:documents")


class Municipality(Orderable):
    name = models.CharField("nome", max_length=80)
    uf = models.CharField("UF", max_length=2, choices=UF_CHOICES, blank=True)
    slug = models.SlugField("slug", unique=True)

    class Meta(Orderable.Meta):
        verbose_name = "município (editais)"
        verbose_name_plural = "municípios (editais)"

    def __str__(self):
        return f"{self.name}/{self.uf}" if self.uf else self.name

    def get_absolute_url(self):
        return reverse("transparency:notices") + f"?m={self.slug}"


class Notice(Orderable):
    KINDS = [("aquisicao", "Aviso de aquisição"), ("contratacao", "Aviso de contratação"),
             ("edital", "Edital / processo seletivo")]
    municipality = models.ForeignKey(Municipality, on_delete=models.CASCADE, related_name="notices",
                                     verbose_name="município")
    kind = models.CharField("tipo", max_length=12, choices=KINDS, default="contratacao")
    title = models.CharField("título", max_length=300)
    file = models.FileField("arquivo", upload_to="notices/", blank=True)
    url = models.URLField("link externo", max_length=400, blank=True)
    published_on = models.DateField("data de publicação", null=True, blank=True)

    class Meta:
        verbose_name = "edital / aviso"
        verbose_name_plural = "editais e avisos"
        ordering = ["municipality__order", "-published_on", "order"]

    def __str__(self):
        return self.title

    @property
    def href(self):
        return self.file.url if self.file else self.url

    def get_absolute_url(self):
        return self.municipality.get_absolute_url()
