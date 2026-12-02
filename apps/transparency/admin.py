from django.contrib import admin
from unfold.admin import TabularInline

from apps.core.admin_base import PreviewAdmin, SingletonAdmin

from .models import Document, DocumentGroup, Municipality, Notice, TransparencyPage


@admin.register(TransparencyPage)
class TransparencyPageAdmin(SingletonAdmin):
    fieldsets = [
        ("Introdução", {"fields": ["title", "intro", "notices_intro"], "classes": ["tab"]}),
        ("LGPD", {"fields": ["lgpd_title", "lgpd_text", "lgpd_file", "lgpd_url"], "classes": ["tab"]}),
        ("Compliance", {"fields": ["compliance_title", "compliance_text", "compliance_file",
                                   "compliance_url"], "classes": ["tab"]}),
    ]


class DocumentInline(TabularInline):
    model = Document
    extra = 0
    ordering_field = "order"
    hide_ordering_field = True
    fields = ["title", "file", "url", "date", "order"]


@admin.register(DocumentGroup)
class DocumentGroupAdmin(PreviewAdmin):
    list_display = ["name", "order"]
    list_editable = ["order"]
    inlines = [DocumentInline]
    preview_path = "/transparencia/documentacao/"


@admin.register(Document)
class DocumentAdmin(PreviewAdmin):
    list_display = ["title", "group", "date", "order"]
    list_filter = ["group"]
    list_editable = ["order"]
    search_fields = ["title"]


class NoticeInline(TabularInline):
    model = Notice
    extra = 0
    fields = ["kind", "title", "file", "url", "published_on"]


@admin.register(Municipality)
class MunicipalityAdmin(PreviewAdmin):
    list_display = ["__str__", "order"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ["name"]}
    inlines = [NoticeInline]


@admin.register(Notice)
class NoticeAdmin(PreviewAdmin):
    list_display = ["title", "municipality", "kind", "published_on"]
    list_filter = ["municipality", "kind"]
    search_fields = ["title"]
