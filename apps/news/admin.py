from django.contrib import admin
from unfold.decorators import display

from apps.core.admin_base import PreviewAdmin

from .models import Category, Post


@admin.register(Category)
class CategoryAdmin(PreviewAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ["name"]}
    preview_path = "/noticias/"


@admin.register(Post)
class PostAdmin(PreviewAdmin):
    list_display = ["title", "category", "published_at", "status", "is_featured"]
    list_filter = ["category", "is_published", "is_featured", "published_at"]
    search_fields = ["title", "excerpt", "body"]
    prepopulated_fields = {"slug": ["title"]}
    date_hierarchy = "published_at"
    fieldsets = [
        (None, {"fields": ["title", "slug", ("category", "location"),
                           ("published_at", "is_published", "is_featured"), "cover",
                           "excerpt", "body"]}),
    ]

    @display(description="status", label={"Publicado": "success", "Rascunho": "warning"})
    def status(self, obj):
        return "Publicado" if obj.is_published else "Rascunho"
