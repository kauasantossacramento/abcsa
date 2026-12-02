import json
from pathlib import Path

from django.conf import settings
from django.template.response import TemplateResponse
from functools import lru_cache

from apps.core.models import Institutional, Location, Stat
from apps.projects.models import Project, System

from .models import Presentation, Slide

MAP_FILE = Path(settings.BASE_DIR) / "apps" / "presentation" / "data" / "brazil-states.json"


@lru_cache(maxsize=1)
def brazil_states():
    return json.loads(MAP_FILE.read_text(encoding="utf-8"))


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
