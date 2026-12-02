from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from unfold.admin import ModelAdmin, StackedInline, TabularInline
from unfold.decorators import display
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .admin_base import PreviewAdmin, SingletonAdmin
from .models import (Address, BoardMember, ContactMessage, HighlightCard, HomePage,
                     Institutional, Location, MenuItem, Page, PageBlock, SiteSettings, Stat,
                     Subscriber, Value)

# ---------------------------------------------------------------- auth (tema unfold)
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


# ---------------------------------------------------------------- configurações
class AddressInline(TabularInline):
    model = Address
    extra = 0
    tab = True


@admin.register(SiteSettings)
class SiteSettingsAdmin(SingletonAdmin):
    inlines = [AddressInline]
    fieldsets = [
        ("Identidade", {"fields": ["name", "acronym", "tagline", "seo_description",
                                    ("logo", "logo_light")], "classes": ["tab"]}),
        ("Contato", {"fields": [("phone", "phone_secondary"), ("whatsapp", "email"),
                                 ("instagram_url", "instagram_handle"), "hours", "ged_url"],
                     "classes": ["tab"]}),
        ("Rodapé e newsletter", {"fields": ["footer_about", "newsletter_title", "newsletter_text",
                                             "copyright"], "classes": ["tab"]}),
        ("Cores da marca", {"fields": [("color_primary", "color_secondary", "color_accent")],
                            "classes": ["tab"],
                            "description": "Aplicadas em todo o site via variáveis CSS."}),
    ]


@admin.register(MenuItem)
class MenuItemAdmin(PreviewAdmin):
    list_display = ["__str__", "url", "order", "is_active"]
    list_editable = ["order", "is_active"]
    list_filter = ["parent", "is_active"]
    search_fields = ["label", "url"]
    ordering = ["parent__order", "order"]


# ---------------------------------------------------------------- home
class HighlightCardInline(TabularInline):
    model = HighlightCard
    extra = 0
    tab = True
    ordering_field = "order"
    hide_ordering_field = True


@admin.register(HomePage)
class HomePageAdmin(SingletonAdmin):
    inlines = [HighlightCardInline]
    fieldsets = [
        ("Hero (topo)", {"fields": ["hero_kicker", "hero_title", "hero_highlight", "hero_text",
                                    "hero_image", ("hero_cta_label", "hero_cta_url"),
                                    ("hero_cta2_label", "hero_cta2_url")], "classes": ["tab"]}),
        ("Quem somos", {"fields": ["about_kicker", "about_title", "about_text",
                                   ("about_image", "about_image_2")], "classes": ["tab"]}),
        ("Projetos", {"fields": ["projects_kicker", "projects_title", "projects_text"],
                      "classes": ["tab"]}),
        ("Números", {"fields": ["stats_kicker", "stats_title", "stats_text"], "classes": ["tab"],
                     "description": "Os valores são editados em Atuação › Indicadores."}),
        ("ABCSA EDUCA", {"fields": ["educa_kicker", "educa_title", "educa_text", "educa_image",
                                    ("educa_cta_label", "educa_cta_url")], "classes": ["tab"]}),
        ("Presença", {"fields": ["presence_kicker", "presence_title", "presence_text"],
                      "classes": ["tab"]}),
        ("Notícias e contato", {"fields": ["news_kicker", "news_title", "cta_title", "cta_text",
                                           ("cta_label", "cta_url"), "contact_kicker",
                                           "contact_title", "contact_text"], "classes": ["tab"]}),
    ]


@admin.register(Stat)
class StatAdmin(PreviewAdmin):
    list_display = ["label", "display_value", "order", "show_on_home", "show_on_presentation"]
    list_editable = ["order", "show_on_home", "show_on_presentation"]

    @display(description="valor")
    def display_value(self, obj):
        return f"{obj.prefix}{obj.value}{obj.suffix}"


# ---------------------------------------------------------------- institucional
class ValueInline(StackedInline):
    model = Value
    extra = 0
    tab = True
    ordering_field = "order"
    hide_ordering_field = True


@admin.register(Institutional)
class InstitutionalAdmin(SingletonAdmin):
    inlines = [ValueInline]
    fieldsets = [
        ("Topo", {"fields": ["hero_kicker", "hero_title", "hero_text", "hero_image"],
                  "classes": ["tab"]}),
        ("Quem somos", {"fields": ["about_title", "about_text", "about_image"], "classes": ["tab"]}),
        ("Missão e visão", {"fields": ["mission", "vision", "purpose_image", "quote"],
                            "classes": ["tab"]}),
        ("Valores", {"fields": ["values_title", "values_text"], "classes": ["tab"]}),
        ("Governança", {"fields": ["governance_title", "governance_text", "ethics_text",
                                   "governance_image"], "classes": ["tab"]}),
    ]


@admin.register(BoardMember)
class BoardMemberAdmin(PreviewAdmin):
    list_display = ["name", "role", "group", "order", "is_active"]
    list_editable = ["order", "is_active"]
    list_filter = ["group", "is_active"]
    search_fields = ["name", "role"]


@admin.register(Location)
class LocationAdmin(PreviewAdmin):
    list_display = ["name", "uf", "kind", "area", "metric", "order", "is_active"]
    list_editable = ["order", "is_active"]
    list_filter = ["uf", "kind", "area"]
    search_fields = ["name", "headline", "description"]
    fieldsets = [
        (None, {"fields": [("name", "uf"), ("kind", "area"), ("latitude", "longitude"),
                           "headline", "description", ("instrument", "metric", "since"),
                           ("order", "is_active")]}),
    ]


# ---------------------------------------------------------------- páginas livres
class PageBlockInline(StackedInline):
    model = PageBlock
    extra = 0
    ordering_field = "order"
    hide_ordering_field = True
    fields = [("layout", "dark"), "kicker", "title", "body", "image", "items",
              ("button_label", "button_url"), "order"]


@admin.register(Page)
class PageAdmin(PreviewAdmin):
    list_display = ["title", "slug", "is_published", "updated_at"]
    prepopulated_fields = {"slug": ["title"]}
    inlines = [PageBlockInline]
    fields = ["title", "slug", "kicker", "subtitle", "hero_image", "is_published"]


# ---------------------------------------------------------------- comunicação
@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ["name", "email", "subject", "created_at", "read_badge"]
    list_filter = ["is_read", "created_at"]
    search_fields = ["name", "email", "subject", "message"]
    readonly_fields = ["name", "email", "phone", "subject", "message", "created_at"]
    actions = ["mark_read"]

    def has_add_permission(self, request):
        return False

    @display(description="status", label={"Lida": "success", "Nova": "warning"})
    def read_badge(self, obj):
        return "Lida" if obj.is_read else "Nova"

    @admin.action(description="Marcar como lida")
    def mark_read(self, request, queryset):
        queryset.update(is_read=True)

    def change_view(self, request, object_id, form_url="", extra_context=None):
        ContactMessage.objects.filter(pk=object_id).update(is_read=True)
        return super().change_view(request, object_id, form_url, extra_context)


@admin.register(Subscriber)
class SubscriberAdmin(ModelAdmin):
    list_display = ["email", "created_at"]
    search_fields = ["email"]
