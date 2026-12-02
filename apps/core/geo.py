"""Projeção geográfica -> coordenadas do SVG do mapa do Brasil.

O mapa vem de @svg-maps/brazil (CC BY 4.0, viewBox 0 0 613 639), que usa
projeção de Mercator. A calibração foi feita a partir dos extremos do país:
oeste do Acre (lon -73.99 -> x 0.3), leste da Paraíba (lon -34.79 -> x 612.3),
norte de Roraima (lat 5.27 -> y 0.3) e sul do RS (lat -33.75 -> y 638.8).
"""
import math

VIEWBOX = (613, 639)
_LON0, _X0 = -73.99, 0.3
_LAT0, _Y0 = 5.27, 0.3
_PX_PER_DEG = (612.3 - 0.3) / (-34.79 - -73.99)
_PX_PER_RAD = _PX_PER_DEG * 180 / math.pi


def _merc(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def project(lon, lat):
    x = (lon - _LON0) * _PX_PER_DEG + _X0
    y = (_merc(_LAT0) - _merc(lat)) * _PX_PER_RAD + _Y0
    return x, y


@__import__("functools").lru_cache(maxsize=1)
def brazil_states():
    """Paths SVG dos 27 estados (ver apps/presentation/data/brazil-states.json)."""
    import json
    from pathlib import Path
    f = Path(__file__).resolve().parents[1] / "presentation" / "data" / "brazil-states.json"
    return json.loads(f.read_text(encoding="utf-8"))
