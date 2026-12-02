from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import MD_HELP


class Category(models.Model):
    name = models.CharField("nome", max_length=60)
    slug = models.SlugField("slug", unique=True)
    color = models.CharField("cor", max_length=7, default="#53B04B")

    class Meta:
        verbose_name = "categoria"
        verbose_name_plural = "categorias"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PublishedManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(is_published=True, published_at__lte=timezone.now())


class Post(models.Model):
    title = models.CharField("título", max_length=220)
    slug = models.SlugField("slug", max_length=230, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                 related_name="posts", verbose_name="categoria")
    published_at = models.DateTimeField("publicado em", default=timezone.now)
    cover = models.ImageField("imagem de capa", upload_to="news/", blank=True)
    excerpt = models.TextField("resumo", blank=True)
    body = models.TextField("conteúdo", help_text=MD_HELP)
    location = models.CharField("local", max_length=80, blank=True, help_text="Ex.: Lagoa da Canoa/AL")
    is_published = models.BooleanField("publicado", default=True)
    is_featured = models.BooleanField("destaque", default=False)

    objects = models.Manager()
    published = PublishedManager()

    class Meta:
        verbose_name = "notícia"
        verbose_name_plural = "notícias"
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "noticia"
            slug, n = base, 2
            while Post.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("news:detail", args=[self.slug])

    @property
    def summary(self):
        return self.excerpt or self.body[:220]

    @property
    def reading_minutes(self):
        return max(1, round(len(self.body.split()) / 200))
