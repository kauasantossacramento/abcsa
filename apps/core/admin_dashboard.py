from django.utils import timezone


def dashboard_callback(request, context):
    from apps.core.models import ContactMessage, Location, Stat
    from apps.news.models import Post
    from apps.presentation.models import Slide
    from apps.projects.models import Project
    from apps.transparency.models import Document, Notice

    context.update({
        "kpis": [
            {"title": "Projetos publicados", "value": Project.objects.filter(is_published=True).count(),
             "icon": "rocket_launch", "link": "/admin/projects/project/"},
            {"title": "Notícias", "value": Post.objects.count(), "icon": "newspaper",
             "link": "/admin/news/post/"},
            {"title": "Locais no mapa", "value": Location.objects.filter(is_active=True).count(),
             "icon": "location_on", "link": "/admin/core/location/"},
            {"title": "Mensagens novas", "value": ContactMessage.objects.filter(is_read=False).count(),
             "icon": "mail", "link": "/admin/core/contactmessage/"},
            {"title": "Documentos", "value": Document.objects.count(), "icon": "description",
             "link": "/admin/transparency/document/"},
            {"title": "Editais e avisos", "value": Notice.objects.count(), "icon": "gavel",
             "link": "/admin/transparency/notice/"},
            {"title": "Slides ativos", "value": Slide.objects.filter(is_active=True).count(),
             "icon": "view_carousel", "link": "/admin/presentation/slide/"},
            {"title": "Indicadores", "value": Stat.objects.count(), "icon": "monitoring",
             "link": "/admin/core/stat/"},
        ],
        "shortcuts": [
            ("Editar página inicial", "/admin/core/homepage/", "home"),
            ("Editar institucional", "/admin/core/institutional/", "apartment"),
            ("Nova notícia", "/admin/news/post/add/", "add_circle"),
            ("Editar apresentação", "/admin/presentation/slide/", "slideshow"),
            ("Cores e contatos", "/admin/core/sitesettings/", "palette"),
        ],
        "latest_posts": Post.objects.order_by("-published_at")[:5],
        "latest_messages": ContactMessage.objects.all()[:5],
        "today": timezone.localdate(),
    })
    return context
