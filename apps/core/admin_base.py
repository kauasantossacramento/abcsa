from django.shortcuts import redirect
from django.urls import reverse
from unfold.admin import ModelAdmin

from .admin_preview import LivePreviewMixin


class PreviewAdmin(LivePreviewMixin, ModelAdmin):
    """ModelAdmin padrão do projeto: Unfold + pré-visualização ao vivo."""

    compressed_fields = True
    warn_unsaved_form = True


class SingletonAdmin(PreviewAdmin):
    def has_add_permission(self, request):
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.load()
        info = self.model._meta.app_label, self.model._meta.model_name
        return redirect(reverse("admin:%s_%s_change" % info, args=[obj.pk]))
