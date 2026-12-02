import re

import markdown as md
import nh3
from django import template
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

_ALLOWED = {"p", "br", "strong", "em", "b", "i", "u", "a", "ul", "ol", "li", "h2", "h3", "h4",
            "blockquote", "code", "pre", "hr", "img", "span", "table", "thead", "tbody", "tr",
            "th", "td"}


@register.filter
def markdown(value):
    """Converte Markdown em HTML sanitizado."""
    if not value:
        return ""
    html = md.markdown(str(value), extensions=["extra", "sane_lists", "nl2br"])
    return mark_safe(nh3.clean(html, tags=_ALLOWED, attributes={
        "a": {"href", "title", "target"}, "img": {"src", "alt"}, "span": {"class"}}))


@register.simple_tag
def img(field, fallback=""):
    """URL de um ImageField com fallback para um arquivo estático."""
    try:
        if field:
            return field.url
    except ValueError:
        pass
    return static(fallback) if fallback else ""


@register.filter
def highlight(text, word):
    """Envolve `word` em <span class="grad"> dentro de `text`."""
    from django.utils.html import escape
    text = escape(text or "")
    if word:
        w = escape(word)
        text = text.replace(w, f'<span class="grad">{w}</span>', 1)
    return mark_safe(text)


@register.filter
def split_words(text, highlight=""):
    """Divide um título em spans por palavra (animação). Palavras de `highlight` ganham gradiente."""
    from django.utils.html import escape
    words = (text or "").split()
    hl = (highlight or "").split()
    start = -1
    if hl:
        for i in range(len(words) - len(hl) + 1):
            if words[i:i + len(hl)] == hl:
                start = i
                break
    out = []
    for i, w in enumerate(words):
        cls = ' class="grad"' if start >= 0 and start <= i < start + len(hl) else ""
        out.append(f'<span class="w"><span{cls}>{escape(w)}</span></span>')
    return mark_safe(" ".join(out))


@register.filter
def thousands(value):
    try:
        return f"{int(value):,}".replace(",", ".")
    except (TypeError, ValueError):
        return value


@register.simple_tag
def icon(name, cls=""):
    if not name:
        return ""
    return format_html('<span class="ms {}" aria-hidden="true">{}</span>', cls, name)


@register.filter
def digits(value):
    return re.sub(r"\D", "", value or "")


@register.inclusion_tag("partials/brazil_map.html")
def brazil_map(locations, variant="dark", labels=False, map_id="map"):
    from apps.core.geo import brazil_states
    locations = list(locations)
    data = brazil_states()
    active = {loc.uf for loc in locations}
    return {"states": data["states"], "viewbox": data["viewBox"], "locations": locations,
            "active": active, "variant": variant, "labels": labels, "map_id": map_id}
