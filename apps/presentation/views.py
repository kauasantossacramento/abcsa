from django.template.response import TemplateResponse

from apps.core.geo import brazil_states
from apps.core.models import Institutional, Location, Stat
from apps.projects.models import Project, System

from .models import Presentation, Slide



def index(request):
    locations = list(Location.objects.filter(is_active=True))
    ufs = sorted({loc.uf for loc in locations})
    return TemplateResponse(request, "presentation/index.html", {
        "deck": Presentation.load(),
        "slides": Slide.objects.filter(is_active=True).select_related("project")
                                .prefetch_related("project__items"),
        "institutional": Institutional.load(),
        "stats": Stat.objects.filter(show_on_presentation=True),
        "projects": Project.objects.filter(is_published=True),
        "systems": System.objects.all(),
        "locations": locations,
        "active_ufs": ufs,
        "states": brazil_states(),
        "cities_count": len({(loc.name, loc.uf) for loc in locations if loc.kind != "sede"}),
    })
