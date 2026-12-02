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
def split_words(text):
    """Divide um título em spans por palavra (para animações de revelação)."""
    from django.utils.html import escape
    words = escape(text or "").split()
    return mark_safe(" ".join(f'<span class="w"><span>{w}</span></span>' for w in words))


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
