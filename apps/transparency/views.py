from django.template.response import TemplateResponse

from .models import DocumentGroup, Municipality, Notice, TransparencyPage


def index(request):
    return TemplateResponse(request, "transparency/index.html", {
        "page": TransparencyPage.load(),
        "groups": DocumentGroup.objects.prefetch_related("documents"),
        "municipalities": Municipality.objects.all(),
    })


def documents(request):
    return TemplateResponse(request, "transparency/documents.html", {
        "page": TransparencyPage.load(),
        "groups": DocumentGroup.objects.prefetch_related("documents")})


def notices(request):
    municipalities = list(Municipality.objects.all())
    slug = request.GET.get("m") or (municipalities[0].slug if municipalities else None)
    current = next((m for m in municipalities if m.slug == slug), None)
    qs = Notice.objects.filter(municipality=current) if current else Notice.objects.none()
    kind = request.GET.get("tipo")
    if kind:
        qs = qs.filter(kind=kind)
    return TemplateResponse(request, "transparency/notices.html", {
        "page": TransparencyPage.load(), "municipalities": municipalities, "current": current,
        "notices": qs, "kinds": Notice.KINDS, "kind": kind})
