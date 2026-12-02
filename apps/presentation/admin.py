from django.contrib import admin

from apps.core.admin_base import PreviewAdmin, SingletonAdmin

from .models import Presentation, Slide


@admin.register(Presentation)
class PresentationAdmin(SingletonAdmin):
    pass


@admin.register(Slide)
class SlideAdmin(PreviewAdmin):
    list_display = ["__str__", "kind", "theme", "order", "is_active"]
    list_editable = ["order", "is_active"]
    list_filter = ["kind", "theme", "is_active"]
    fieldsets = [
        (None, {"fields": [("kind", "theme"), ("order", "is_active"), "kicker", "title",
                           "subtitle", "body", "items", "image", "project", "notes"]}),
    ]
