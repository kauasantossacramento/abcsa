from .models import MenuItem, SiteSettings


def site(request):
    menu = list(MenuItem.objects.filter(is_active=True, parent__isnull=True)
                .prefetch_related("children"))
    return {
        "site": SiteSettings.load(),
        "menu": menu,
        "overlay_header": True,
        "is_preview": getattr(request, "is_preview", False),
    }
