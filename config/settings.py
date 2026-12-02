"""Configurações do projeto ABCSA (Django)."""
import os
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY", "dev-insecure-abcsa-troque-esta-chave-em-producao"
)
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "*").split(",")
CSRF_TRUSTED_ORIGINS = [
    o for o in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",") if o
]

INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "whitenoise.runserver_nostatic",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "apps.core",
    "apps.projects",
    "apps.news",
    "apps.transparency",
    "apps.presentation",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Maceio"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
X_FRAME_OPTIONS = "SAMEORIGIN"
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# ---------------------------------------------------------------------------
# Painel administrativo (django-unfold)
# ---------------------------------------------------------------------------
UNFOLD = {
    "SITE_TITLE": "ABCSA · Painel",
    "SITE_HEADER": "ABCSA",
    "SITE_SUBHEADER": "Gestão de conteúdo",
    "SITE_URL": "/",
    "SITE_SYMBOL": "favorite",
    "SITE_ICON": lambda request: static("img/brand/abcsa-symbol.png"),
    "SITE_FAVICONS": [
        {"rel": "icon", "sizes": "32x32", "type": "image/png",
         "href": lambda request: static("img/brand/favicon.png")},
    ],
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "BORDER_RADIUS": "10px",
    "COLORS": {
        "primary": {
            "50": "oklch(97% .02 275)",
            "100": "oklch(93% .04 275)",
            "200": "oklch(86% .07 275)",
            "300": "oklch(76% .1 275)",
            "400": "oklch(64% .12 275)",
            "500": "oklch(52% .12 275)",
            "600": "oklch(44% .11 275)",
            "700": "oklch(38% .095 275)",
            "800": "oklch(32% .08 275)",
            "900": "oklch(27% .065 275)",
            "950": "oklch(20% .05 275)",
        },
    },
    "STYLES": [lambda request: static("admin/abcsa-admin.css")],
    "DASHBOARD_CALLBACK": "apps.core.admin_dashboard.dashboard_callback",
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Visão geral"),
                "items": [
                    {"title": _("Painel"), "icon": "dashboard", "link": reverse_lazy("admin:index")},
                    {"title": _("Ver site"), "icon": "open_in_new", "link": "/"},
                    {"title": _("Ver apresentação"), "icon": "slideshow", "link": "/apresentacao/"},
                ],
            },
            {
                "title": _("Site"),
                "items": [
                    {"title": _("Configurações gerais"), "icon": "settings", "link": reverse_lazy("admin:core_sitesettings_changelist")},
                    {"title": _("Página inicial"), "icon": "home", "link": reverse_lazy("admin:core_homepage_changelist")},
                    {"title": _("Institucional"), "icon": "apartment", "link": reverse_lazy("admin:core_institutional_changelist")},
                    {"title": _("Páginas livres"), "icon": "article", "link": reverse_lazy("admin:core_page_changelist")},
                    {"title": _("Menu"), "icon": "menu", "link": reverse_lazy("admin:core_menuitem_changelist")},
                    {"title": _("Governança"), "icon": "groups", "link": reverse_lazy("admin:core_boardmember_changelist")},
                    {"title": _("Presença territorial"), "icon": "location_on", "link": reverse_lazy("admin:core_location_changelist")},
                ],
            },
            {
                "title": _("Atuação"),
                "items": [
                    {"title": _("Projetos"), "icon": "rocket_launch", "link": reverse_lazy("admin:projects_project_changelist")},
                    {"title": _("Sistemas digitais"), "icon": "devices", "link": reverse_lazy("admin:projects_system_changelist")},
                    {"title": _("Indicadores"), "icon": "monitoring", "link": reverse_lazy("admin:core_stat_changelist")},
                ],
            },
            {
                "title": _("Comunicação"),
                "items": [
                    {"title": _("Notícias"), "icon": "newspaper", "link": reverse_lazy("admin:news_post_changelist")},
                    {"title": _("Categorias"), "icon": "label", "link": reverse_lazy("admin:news_category_changelist")},
                    {"title": _("Mensagens de contato"), "icon": "mail", "link": reverse_lazy("admin:core_contactmessage_changelist")},
                    {"title": _("Newsletter"), "icon": "alternate_email", "link": reverse_lazy("admin:core_subscriber_changelist")},
                ],
            },
            {
                "title": _("Transparência"),
                "items": [
                    {"title": _("Página de transparência"), "icon": "visibility", "link": reverse_lazy("admin:transparency_transparencypage_changelist")},
                    {"title": _("Grupos de documentos"), "icon": "folder_open", "link": reverse_lazy("admin:transparency_documentgroup_changelist")},
                    {"title": _("Documentos"), "icon": "description", "link": reverse_lazy("admin:transparency_document_changelist")},
                    {"title": _("Editais e avisos"), "icon": "gavel", "link": reverse_lazy("admin:transparency_notice_changelist")},
                    {"title": _("Municípios (editais)"), "icon": "map", "link": reverse_lazy("admin:transparency_municipality_changelist")},
                ],
            },
            {
                "title": _("Apresentação"),
                "items": [
                    {"title": _("Configurar apresentação"), "icon": "tune", "link": reverse_lazy("admin:presentation_presentation_changelist")},
                    {"title": _("Slides"), "icon": "view_carousel", "link": reverse_lazy("admin:presentation_slide_changelist")},
                ],
            },
            {
                "title": _("Acesso"),
                "items": [
                    {"title": _("Usuários"), "icon": "person", "link": reverse_lazy("admin:auth_user_changelist")},
                    {"title": _("Grupos"), "icon": "group", "link": reverse_lazy("admin:auth_group_changelist")},
                ],
            },
        ],
    },
}
SERVE_MEDIA = os.environ.get("DJANGO_SERVE_MEDIA", "1") == "1"

# Produção atrás de HTTPS (defina DJANGO_HTTPS=1)
if os.environ.get("DJANGO_HTTPS") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
