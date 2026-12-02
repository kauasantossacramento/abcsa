from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse

from apps.core.models import Location, Stat

from .models import Project, System


def _qs(request):
    qs = Project.objects.prefetch_related("items", "gallery")
    return qs if request.user.is_staff else qs.filter(is_published=True)


def project_list(request):
    return TemplateResponse(request, "projects/list.html", {
        "projects": _qs(request), "systems": System.objects.all()})


def project_detail(request, slug):
    project = get_object_or_404(_qs(request), slug=slug)
    others = Project.objects.filter(is_published=True).exclude(pk=project.pk)
    ctx = {"project": project, "others": others,
           "locations": Location.objects.filter(is_active=True, area=project.area)}
    if project.is_featured:
        ctx["stats"] = Stat.objects.filter(show_on_home=True)
    return TemplateResponse(request, "projects/detail.html", ctx)


def systems(request):
    return TemplateResponse(request, "projects/systems.html", {"systems": System.objects.all()})
