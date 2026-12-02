from django.contrib import admin
from unfold.admin import StackedInline, TabularInline

from apps.core.admin_base import PreviewAdmin

from .models import Project, ProjectImage, ProjectItem, System


class ProjectItemInline(StackedInline):
    model = ProjectItem
    extra = 0
    tab = True
    ordering_field = "order"
    hide_ordering_field = True
    fields = [("kind", "acronym", "icon"), "title", "text", "image", "order"]


class ProjectImageInline(TabularInline):
    model = ProjectImage
    extra = 0
    tab = True
    ordering_field = "order"
    hide_ordering_field = True


@admin.register(Project)
class ProjectAdmin(PreviewAdmin):
    list_display = ["name", "area", "order", "is_featured", "is_published"]
    list_editable = ["order", "is_featured", "is_published"]
    list_filter = ["area", "is_published"]
    prepopulated_fields = {"slug": ["name"]}
    inlines = [ProjectItemInline, ProjectImageInline]
    fieldsets = [
        ("Identificação", {"fields": [("name", "slug"), ("area", "icon", "color"), "tagline",
                                       ("is_featured", "is_published", "order")],
                           "classes": ["tab"]}),
        ("Conteúdo", {"fields": ["summary", "body", "objective_title", "objective", "impact"],
                      "classes": ["tab"]}),
        ("Imagens", {"fields": ["cover_image", "card_image"], "classes": ["tab"]}),
    ]


@admin.register(System)
class SystemAdmin(PreviewAdmin):
    list_display = ["name", "url", "order"]
    list_editable = ["order"]
    prepopulated_fields = {"slug": ["name"]}
