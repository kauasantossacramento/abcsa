from django.db import models
from django.urls import reverse

from apps.core.models import MD_HELP, Orderable, SingletonModel


class Presentation(SingletonModel):
    title = models.CharField("título", max_length=150, default="ABCSA · Apresentação institucional")
    autoplay = models.BooleanField("avançar automaticamente", default=False)
    interval = models.PositiveIntegerField("intervalo do autoplay (segundos)", default=9)
    show_progress = models.BooleanField("exibir barra de progresso", default=True)
    footer_label = models.CharField("rodapé dos slides", max_length=120, blank=True,
                                    default="abcsa.org.br")

    class Meta:
        verbose_name = "configuração da apresentação"
        verbose_name_plural = "configuração da apresentação"

    def __str__(self):
        return "Configuração da apresentação"

    def get_absolute_url(self):
        return reverse("presentation:index")


class Slide(Orderable):
    KINDS = [
        ("cover", "Capa"),
        ("statement", "Frase de impacto"),
        ("about", "Quem somos (texto + imagem)"),
        ("purpose", "Missão e visão"),
        ("values", "Valores (da página institucional)"),
        ("map", "Mapa do Brasil (presença territorial)"),
        ("stats", "Indicadores"),
        ("projects", "Visão geral dos projetos"),
        ("project", "Projeto em destaque"),
        ("systems", "Sistemas digitais"),
        ("model", "Modelo de atuação (etapas)"),
        ("governance", "Governança e transparência"),
        ("contact", "Encerramento / contato"),
    ]
    THEMES = [("dark", "Escuro (índigo)"), ("light", "Claro"), ("green", "Verde"),
              ("image", "Imagem de fundo")]
    kind = models.CharField("tipo", max_length=12, choices=KINDS)
    theme = models.CharField("tema", max_length=8, choices=THEMES, default="dark")
    kicker = models.CharField("sobretítulo", max_length=100, blank=True)
    title = models.CharField("título", max_length=200, blank=True)
    subtitle = models.TextField("subtítulo", blank=True)
    body = models.TextField("texto", blank=True, help_text=MD_HELP)
    items = models.TextField("itens", blank=True,
                             help_text="Para 'Modelo de atuação': uma etapa por linha no formato Título | Descrição")
    image = models.ImageField("imagem", upload_to="slides/", blank=True)
    project = models.ForeignKey("projects.Project", null=True, blank=True, on_delete=models.SET_NULL,
                                verbose_name="projeto (para 'Projeto em destaque')")
    notes = models.TextField("notas do apresentador", blank=True)
    is_active = models.BooleanField("ativo", default=True)

    class Meta(Orderable.Meta):
        verbose_name = "slide"
        verbose_name_plural = "slides"

    def __str__(self):
        return f"{self.order:02d} · {self.get_kind_display()} — {self.title or self.kicker}"

    def get_absolute_url(self):
        return reverse("presentation:index") + f"?slide={self.pk}"

    @property
    def item_list(self):
        out = []
        for line in self.items.splitlines():
            if line.strip():
                parts = [p.strip() for p in line.split("|")]
                out.append({"title": parts[0], "text": parts[1] if len(parts) > 1 else ""})
        return out
