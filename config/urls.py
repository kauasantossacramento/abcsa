from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "ABCSA"
admin.site.site_title = "ABCSA · Painel"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.projects.urls")),
    path("", include("apps.news.urls")),
    path("", include("apps.transparency.urls")),
    path("", include("apps.presentation.urls")),
    path("", include("apps.core.urls")),
]

if settings.DEBUG or settings.SERVE_MEDIA:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
