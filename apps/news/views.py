from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.template.response import TemplateResponse

from .models import Category, Post


def post_list(request, category=None):
    qs = Post.published.select_related("category")
    cat = None
    if category:
        cat = get_object_or_404(Category, slug=category)
        qs = qs.filter(category=cat)
    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q) | Q(location__icontains=q))
    page = Paginator(qs, 9).get_page(request.GET.get("page"))
    return TemplateResponse(request, "news/list.html", {
        "page_obj": page, "categories": Category.objects.all(), "category": cat, "q": q})


def post_detail(request, slug):
    qs = Post.objects.all() if request.user.is_staff else Post.published.all()
    post = get_object_or_404(qs.select_related("category"), slug=slug)
    related = Post.published.exclude(pk=post.pk).filter(category=post.category)[:3]
    return TemplateResponse(request, "news/detail.html", {"post": post, "related": related})
