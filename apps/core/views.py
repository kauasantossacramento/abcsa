from django import forms
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.views.decorators.http import require_POST

from apps.news.models import Post
from apps.projects.models import Project, System

from .models import (BoardMember, ContactMessage, HomePage, Institutional, Location, Page, Stat,
                     Subscriber)


class ContactForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)  # honeypot

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}


def home(request):
    ctx = {
        "home": HomePage.load(),
        "stats": Stat.objects.filter(show_on_home=True),
        "projects": Project.objects.filter(is_published=True),
        "systems": System.objects.all(),
        "locations": Location.objects.filter(is_active=True),
        "posts": Post.published.select_related("category")[:3],
        "form": ContactForm(),
    }
    return TemplateResponse(request, "core/home.html", ctx)


def institutional(request):
    return TemplateResponse(request, "core/institutional.html", {
        "page": Institutional.load(),
        "stats": Stat.objects.filter(show_on_home=True),
    })


def governance(request):
    members = BoardMember.objects.filter(is_active=True)
    groups = [(label, [m for m in members if m.group == key]) for key, label in BoardMember.GROUPS]
    return TemplateResponse(request, "core/governance.html", {
        "page": Institutional.load(),
        "groups": [g for g in groups if g[1]],
    })


def page(request, slug):
    qs = Page.objects.all() if request.user.is_staff else Page.objects.filter(is_published=True)
    obj = get_object_or_404(qs.prefetch_related("blocks"), slug=slug)
    return TemplateResponse(request, "core/page.html", {"page": obj})


def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        if not form.cleaned_data.get("website"):
            form.save()
        messages.success(request, "Mensagem enviada! Retornaremos em breve.")
        return redirect(request.POST.get("next") or "core:contact")
    return TemplateResponse(request, "core/contact.html", {"form": form, "home": HomePage.load()})


@require_POST
def newsletter(request):
    email = (request.POST.get("email") or "").strip().lower()
    try:
        forms.EmailField().clean(email)
        Subscriber.objects.get_or_create(email=email)
        messages.success(request, "Inscrição confirmada na newsletter. Obrigado!")
    except forms.ValidationError:
        messages.error(request, "Informe um e-mail válido.")
    return redirect((request.POST.get("next") or "/") + "#rodape")
