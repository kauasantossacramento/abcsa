from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from . import geo

ICON_HELP = (
    "Nome de um ícone Material Symbols (ex.: school, favorite, monitoring, "
    "theater_comedy). Lista: fonts.google.com/icons"
)
MD_HELP = "Aceita Markdown: **negrito**, *itálico*, listas com '-', links [texto](url)."


class SingletonModel(models.Model):
    """Modelo com uma única linha (pk=1), editável pelo admin."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):  # pragma: no cover - singletons não são apagados
        return None

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Orderable(models.Model):
    order = models.PositiveIntegerField("ordem", default=0, db_index=True)

    class Meta:
        abstract = True
        ordering = ["order", "pk"]


# ---------------------------------------------------------------------------
# Configurações gerais
# ---------------------------------------------------------------------------
class SiteSettings(SingletonModel):
    name = models.CharField("nome completo", max_length=150,
                            default="Associação Brasileira de Consciência Socioambiental")
    acronym = models.CharField("sigla", max_length=20, default="ABCSA")
    tagline = models.CharField("slogan", max_length=200, blank=True,
                               default="Educação que transforma comunidades")
    seo_description = models.TextField("descrição para buscadores", blank=True)
    logo = models.ImageField("logo (fundo claro)", upload_to="brand/", blank=True,
                             help_text="Opcional. Se vazio, usa o logotipo padrão.")
    logo_light = models.ImageField("logo (fundo escuro)", upload_to="brand/", blank=True)
    phone = models.CharField("telefone principal", max_length=40, blank=True)
    phone_secondary = models.CharField("telefone secundário", max_length=40, blank=True)
    whatsapp = models.CharField("WhatsApp (somente números, com DDI)", max_length=20, blank=True)
    email = models.EmailField("e-mail", blank=True)
    instagram_url = models.URLField("Instagram", blank=True)
    instagram_handle = models.CharField("@ do Instagram", max_length=60, blank=True)
    hours = models.CharField("horário de atendimento", max_length=120, blank=True)
    ged_url = models.URLField("link do GED (Gestão de Documentos)", blank=True)
    footer_about = models.TextField("texto institucional do rodapé", blank=True)
    newsletter_title = models.CharField("título da newsletter", max_length=120, blank=True,
                                        default="Assine nossa newsletter")
    newsletter_text = models.CharField("texto da newsletter", max_length=250, blank=True)
    copyright = models.CharField("copyright", max_length=200, blank=True)
    color_primary = models.CharField("cor primária", max_length=7, default="#3B3F75")
    color_secondary = models.CharField("cor secundária", max_length=7, default="#6D9AA8")
    color_accent = models.CharField("cor de destaque", max_length=7, default="#53B04B")

    class Meta:
        verbose_name = "configurações gerais"
        verbose_name_plural = "configurações gerais"

    def __str__(self):
        return "Configurações gerais do site"

    def get_absolute_url(self):
        return reverse("core:home")

    @property
    def whatsapp_link(self):
        digits = "".join(c for c in (self.whatsapp or self.phone) if c.isdigit())
        if not digits:
            return ""
        if not digits.startswith("55"):
            digits = "55" + digits
        return f"https://wa.me/{digits}"


class Address(Orderable):
    settings = models.ForeignKey(SiteSettings, on_delete=models.CASCADE, related_name="addresses")
    label = models.CharField("rótulo", max_length=80, help_text="Ex.: Sede · Belo Horizonte/MG")
    street = models.CharField("endereço", max_length=250)
    city = models.CharField("cidade", max_length=80)
    uf = models.CharField("UF", max_length=2)
    cep = models.CharField("CEP", max_length=12, blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "endereço"
        verbose_name_plural = "endereços"

    def __str__(self):
        return self.label


class MenuItem(Orderable):
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE,
                               related_name="children", verbose_name="item pai")
    label = models.CharField("rótulo", max_length=60)
    url = models.CharField("link", max_length=250, help_text="Ex.: /institucional/ ou https://...")
    description = models.CharField("descrição curta (submenu)", max_length=120, blank=True)
    icon = models.CharField("ícone", max_length=40, blank=True, help_text=ICON_HELP)
    new_tab = models.BooleanField("abrir em nova aba", default=False)
    is_active = models.BooleanField("ativo", default=True)

    class Meta(Orderable.Meta):
        verbose_name = "item de menu"
        verbose_name_plural = "menu"

    def __str__(self):
        return f"{self.parent.label} › {self.label}" if self.parent_id else self.label

    def get_absolute_url(self):
        return self.url if self.url.startswith("/") else reverse("core:home")


# ---------------------------------------------------------------------------
# Página inicial
# ---------------------------------------------------------------------------
class HomePage(SingletonModel):
    hero_kicker = models.CharField("hero · sobretítulo", max_length=120, blank=True)
    hero_title = models.CharField("hero · título", max_length=200)
    hero_highlight = models.CharField("hero · palavra em destaque", max_length=80, blank=True,
                                      help_text="Trecho do título exibido com destaque (gradiente).")
    hero_text = models.TextField("hero · texto", blank=True)
    hero_image = models.ImageField("hero · imagem", upload_to="home/", blank=True)
    hero_cta_label = models.CharField("hero · botão 1", max_length=60, blank=True)
    hero_cta_url = models.CharField("hero · link 1", max_length=250, blank=True)
    hero_cta2_label = models.CharField("hero · botão 2", max_length=60, blank=True)
    hero_cta2_url = models.CharField("hero · link 2", max_length=250, blank=True)

    about_kicker = models.CharField("sobre · sobretítulo", max_length=80, blank=True)
    about_title = models.CharField("sobre · título", max_length=200, blank=True)
    about_text = models.TextField("sobre · texto", blank=True, help_text=MD_HELP)
    about_image = models.ImageField("sobre · imagem", upload_to="home/", blank=True)
    about_image_2 = models.ImageField("sobre · imagem secundária", upload_to="home/", blank=True)

    projects_kicker = models.CharField("projetos · sobretítulo", max_length=80, blank=True)
    projects_title = models.CharField("projetos · título", max_length=200, blank=True)
    projects_text = models.TextField("projetos · texto", blank=True)

    stats_kicker = models.CharField("números · sobretítulo", max_length=80, blank=True)
    stats_title = models.CharField("números · título", max_length=200, blank=True)
    stats_text = models.TextField("números · texto", blank=True)

    educa_kicker = models.CharField("EDUCA · sobretítulo", max_length=80, blank=True)
    educa_title = models.CharField("EDUCA · título", max_length=200, blank=True)
    educa_text = models.TextField("EDUCA · texto", blank=True, help_text=MD_HELP)
    educa_image = models.ImageField("EDUCA · imagem", upload_to="home/", blank=True)
    educa_cta_label = models.CharField("EDUCA · botão", max_length=60, blank=True)
    educa_cta_url = models.CharField("EDUCA · link", max_length=250, blank=True)

    presence_kicker = models.CharField("presença · sobretítulo", max_length=80, blank=True)
    presence_title = models.CharField("presença · título", max_length=200, blank=True)
    presence_text = models.TextField("presença · texto", blank=True)

    news_kicker = models.CharField("notícias · sobretítulo", max_length=80, blank=True)
    news_title = models.CharField("notícias · título", max_length=200, blank=True)

    cta_title = models.CharField("chamada final · título", max_length=200, blank=True)
    cta_text = models.TextField("chamada final · texto", blank=True)
    cta_label = models.CharField("chamada final · botão", max_length=60, blank=True)
    cta_url = models.CharField("chamada final · link", max_length=250, blank=True)

    contact_kicker = models.CharField("contato · sobretítulo", max_length=80, blank=True)
    contact_title = models.CharField("contato · título", max_length=200, blank=True)
    contact_text = models.TextField("contato · texto", blank=True)

    class Meta:
        verbose_name = "página inicial"
        verbose_name_plural = "página inicial"

    def __str__(self):
        return "Página inicial"

    def get_absolute_url(self):
        return reverse("core:home")


class HighlightCard(Orderable):
    home = models.ForeignKey(HomePage, on_delete=models.CASCADE, related_name="cards")
    title = models.CharField("título", max_length=80)
    text = models.CharField("texto", max_length=200)
    icon = models.CharField("ícone", max_length=40, blank=True, help_text=ICON_HELP)
    url = models.CharField("link", max_length=250, blank=True)

    class Meta(Orderable.Meta):
        verbose_name = "card de destaque"
        verbose_name_plural = "cards de destaque (abaixo do hero)"

    def __str__(self):
        return self.title


class Stat(Orderable):
    label = models.CharField("rótulo", max_length=80)
    value = models.PositiveIntegerField("valor")
    prefix = models.CharField("prefixo", max_length=5, blank=True, help_text="Ex.: +")
    suffix = models.CharField("sufixo", max_length=10, blank=True, help_text="Ex.: %, mil")
    icon = models.CharField("ícone", max_length=40, blank=True, help_text=ICON_HELP)
    description = models.CharField("descrição", max_length=200, blank=True)
    show_on_home = models.BooleanField("exibir na página inicial", default=True)
    show_on_presentation = models.BooleanField("exibir na apresentação", default=True)

    class Meta(Orderable.Meta):
        verbose_name = "indicador"
        verbose_name_plural = "indicadores"

    def __str__(self):
        return f"{self.prefix}{self.value}{self.suffix} {self.label}"

    def get_absolute_url(self):
        return reverse("core:home") + "#numeros"


# ---------------------------------------------------------------------------
# Institucional e governança
# ---------------------------------------------------------------------------
class Institutional(SingletonModel):
    hero_kicker = models.CharField("sobretítulo", max_length=80, default="Institucional")
    hero_title = models.CharField("título", max_length=200)
    hero_text = models.TextField("introdução", blank=True)
    hero_image = models.ImageField("imagem do topo", upload_to="institutional/", blank=True)
    about_title = models.CharField("quem somos · título", max_length=120, default="Quem somos")
    about_text = models.TextField("quem somos · texto", blank=True, help_text=MD_HELP)
    about_image = models.ImageField("quem somos · imagem", upload_to="institutional/", blank=True)
    mission = models.TextField("missão", blank=True, help_text=MD_HELP)
    vision = models.TextField("visão", blank=True, help_text=MD_HELP)
    purpose_image = models.ImageField("missão/visão · imagem", upload_to="institutional/", blank=True)
    values_title = models.CharField("valores · título", max_length=120, default="Nossos valores")
    values_text = models.TextField("valores · introdução", blank=True)
    quote = models.TextField("citação de destaque", blank=True)
    governance_title = models.CharField("governança · título", max_length=120, default="Governança")
    governance_text = models.TextField("governança · introdução", blank=True, help_text=MD_HELP)
    ethics_text = models.TextField("governança · compromisso ético", blank=True, help_text=MD_HELP)
    governance_image = models.ImageField("governança · imagem", upload_to="institutional/", blank=True)

    class Meta:
        verbose_name = "institucional"
        verbose_name_plural = "institucional"

    def __str__(self):
        return "Página institucional e governança"

    def get_absolute_url(self):
        return reverse("core:institutional")


class Value(Orderable):
    page = models.ForeignKey(Institutional, on_delete=models.CASCADE, related_name="values")
    name = models.CharField("valor", max_length=60)
    summary = models.CharField("resumo", max_length=200, blank=True)
    description = models.TextField("descrição", blank=True)
    icon = models.CharField("ícone", max_length=40, blank=True, help_text=ICON_HELP)

    class Meta(Orderable.Meta):
        verbose_name = "valor"
        verbose_name_plural = "valores"

    def __str__(self):
        return self.name


class BoardMember(Orderable):
    GROUPS = [
        ("diretoria", "Diretoria executiva"),
        ("fiscal", "Conselho Fiscal"),
        ("administracao", "Conselho de Administração"),
    ]
    name = models.CharField("nome", max_length=120)
    role = models.CharField("cargo", max_length=120)
    group = models.CharField("grupo", max_length=20, choices=GROUPS, default="diretoria")
    photo = models.ImageField("foto", upload_to="board/", blank=True)
    link = models.URLField("link (Lattes, LinkedIn…)", blank=True)
    is_active = models.BooleanField("ativo", default=True)

    class Meta(Orderable.Meta):
        verbose_name = "membro da governança"
        verbose_name_plural = "governança · membros"

    def __str__(self):
        return f"{self.name} — {self.role}"

    def get_absolute_url(self):
        return reverse("core:governance")

    @property
    def initials(self):
        parts = [p for p in self.name.split() if p[0].isupper()]
        return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper() if parts else "?"


# ---------------------------------------------------------------------------
# Presença territorial (usada no site e no mapa da apresentação)
# ---------------------------------------------------------------------------
UF_CHOICES = [
    ("AC", "Acre"), ("AL", "Alagoas"), ("AP", "Amapá"), ("AM", "Amazonas"), ("BA", "Bahia"),
    ("CE", "Ceará"), ("DF", "Distrito Federal"), ("ES", "Espírito Santo"), ("GO", "Goiás"),
    ("MA", "Maranhão"), ("MT", "Mato Grosso"), ("MS", "Mato Grosso do Sul"),
    ("MG", "Minas Gerais"), ("PA", "Pará"), ("PB", "Paraíba"), ("PR", "Paraná"),
    ("PE", "Pernambuco"), ("PI", "Piauí"), ("RJ", "Rio de Janeiro"),
    ("RN", "Rio Grande do Norte"), ("RS", "Rio Grande do Sul"), ("RO", "Rondônia"),
    ("RR", "Roraima"), ("SC", "Santa Catarina"), ("SP", "São Paulo"), ("SE", "Sergipe"),
    ("TO", "Tocantins"),
]


class Location(Orderable):
    KINDS = [
        ("sede", "Sede / escritório"),
        ("projeto", "Projeto em execução"),
        ("parceria", "Nova parceria"),
    ]
    AREAS = [
        ("educacao", "Educação"),
        ("saude", "Saúde"),
        ("gestao", "Gestão"),
        ("cultura", "Cultura"),
        ("institucional", "Institucional"),
    ]
    name = models.CharField("município", max_length=80)
    uf = models.CharField("UF", max_length=2, choices=UF_CHOICES)
    kind = models.CharField("tipo", max_length=12, choices=KINDS, default="projeto")
    area = models.CharField("área principal", max_length=15, choices=AREAS, default="educacao")
    latitude = models.FloatField("latitude", help_text="Ex.: -9.6658")
    longitude = models.FloatField("longitude", help_text="Ex.: -35.7353")
    headline = models.CharField("destaque", max_length=120, blank=True,
                                help_text="Ex.: Sala Google · CTG Níveis 1 a 3")
    description = models.TextField("descrição", blank=True)
    instrument = models.CharField("instrumento de parceria", max_length=160, blank=True,
                                  help_text="Ex.: Termo de Fomento nº 001/2023")
    metric = models.CharField("indicador", max_length=60, blank=True, help_text="Ex.: +2.500 usuários")
    since = models.PositiveIntegerField("desde (ano)", null=True, blank=True)
    is_active = models.BooleanField("ativo", default=True)

    class Meta(Orderable.Meta):
        verbose_name = "local de atuação"
        verbose_name_plural = "presença territorial"

    def __str__(self):
        return f"{self.name}/{self.uf}"

    def get_absolute_url(self):
        return reverse("core:home") + "#presenca"

    @property
    def map_x(self):
        return round(geo.project(self.longitude, self.latitude)[0], 2)

    @property
    def map_y(self):
        return round(geo.project(self.longitude, self.latitude)[1], 2)


# ---------------------------------------------------------------------------
# Páginas livres (construtor por blocos)
# ---------------------------------------------------------------------------
class Page(models.Model):
    title = models.CharField("título", max_length=150)
    slug = models.SlugField("endereço (slug)", unique=True,
                            help_text="A página ficará em /p/<slug>/")
    kicker = models.CharField("sobretítulo", max_length=80, blank=True)
    subtitle = models.TextField("subtítulo", blank=True)
    hero_image = models.ImageField("imagem do topo", upload_to="pages/", blank=True)
    is_published = models.BooleanField("publicada", default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "página livre"
        verbose_name_plural = "páginas livres"
        ordering = ["title"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:50]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("core:page", args=[self.slug])


class PageBlock(Orderable):
    LAYOUTS = [
        ("text", "Texto"),
        ("split_right", "Texto + imagem à direita"),
        ("split_left", "Imagem à esquerda + texto"),
        ("cards", "Cards (um por linha em 'itens')"),
        ("quote", "Citação em destaque"),
        ("cta", "Chamada para ação"),
        ("gallery", "Imagem larga"),
    ]
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="blocks")
    layout = models.CharField("layout", max_length=20, choices=LAYOUTS, default="text")
    kicker = models.CharField("sobretítulo", max_length=80, blank=True)
    title = models.CharField("título", max_length=200, blank=True)
    body = models.TextField("texto", blank=True, help_text=MD_HELP)
    image = models.ImageField("imagem", upload_to="pages/blocks/", blank=True)
    items = models.TextField("itens", blank=True,
                             help_text="Para 'cards': uma linha por card no formato Título | Descrição | ícone")
    button_label = models.CharField("botão", max_length=60, blank=True)
    button_url = models.CharField("link do botão", max_length=250, blank=True)
    dark = models.BooleanField("fundo escuro", default=False)

    class Meta(Orderable.Meta):
        verbose_name = "bloco"
        verbose_name_plural = "blocos de conteúdo"

    def __str__(self):
        return self.title or self.get_layout_display()

    @property
    def card_items(self):
        out = []
        for line in self.items.splitlines():
            if not line.strip():
                continue
            parts = [p.strip() for p in line.split("|")]
            out.append({
                "title": parts[0],
                "text": parts[1] if len(parts) > 1 else "",
                "icon": parts[2] if len(parts) > 2 else "",
            })
        return out


# ---------------------------------------------------------------------------
# Contato
# ---------------------------------------------------------------------------
class ContactMessage(models.Model):
    name = models.CharField("nome", max_length=120)
    email = models.EmailField("e-mail")
    phone = models.CharField("telefone", max_length=40, blank=True)
    subject = models.CharField("assunto", max_length=150, blank=True)
    message = models.TextField("mensagem")
    created_at = models.DateTimeField("recebida em", auto_now_add=True)
    is_read = models.BooleanField("lida", default=False)

    class Meta:
        verbose_name = "mensagem de contato"
        verbose_name_plural = "mensagens de contato"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.subject or 'sem assunto'}"


class Subscriber(models.Model):
    email = models.EmailField("e-mail", unique=True)
    created_at = models.DateTimeField("inscrito em", auto_now_add=True)

    class Meta:
        verbose_name = "inscrito na newsletter"
        verbose_name_plural = "newsletter"
        ordering = ["-created_at"]

    def __str__(self):
        return self.email
