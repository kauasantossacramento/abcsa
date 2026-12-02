from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.core.models import ContactMessage, HomePage, Location
from apps.news.models import Post
from apps.presentation.models import Slide
from apps.projects.models import Project


class SeededTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_abcsa", verbosity=0)
        cls.admin = User.objects.create_superuser("admin", "a@a.com", "pass12345")


class PublicPagesTests(SeededTestCase):
    def test_pages_render(self):
        post = Post.objects.first()
        urls = ["/", "/institucional/", "/governanca/", "/projetos/", "/projetos/mais-acao/",
                "/projetos/mais-saude/", "/projetos/mais-gestao/", "/projetos/mais-cultura/",
                "/sistemas/", "/noticias/", "/noticias/categoria/educacao/", "/noticias/?q=Traipu",
                post.get_absolute_url(), "/transparencia/", "/transparencia/documentacao/",
                "/transparencia/editais/?m=traipu", "/contato/", "/p/seja-parceiro/", "/apresentacao/"]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_home_content(self):
        r = self.client.get("/")
        self.assertContains(r, "transforma")
        self.assertContains(r, 'data-count="3540"')
        self.assertContains(r, "Lagoa da Canoa")

    def test_legacy_redirects(self):
        r = self.client.get("/projeto-mais-acao-2/")
        self.assertRedirects(r, "/projetos/mais-acao/", status_code=301)

    def test_unpublished_project_hidden(self):
        Project.objects.filter(slug="mais-cultura").update(is_published=False)
        self.assertEqual(self.client.get("/projetos/mais-cultura/").status_code, 404)

    def test_contact_form_saves(self):
        r = self.client.post("/contato/", {"name": "Maria", "email": "m@x.com", "message": "Olá"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_honeypot(self):
        self.client.post("/contato/", {"name": "Bot", "email": "b@x.com", "message": "spam",
                                       "website": "http://spam"})
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_map_coordinates_inside_viewbox(self):
        for loc in Location.objects.all():
            self.assertTrue(0 <= loc.map_x <= 613 and 0 <= loc.map_y <= 639, loc)

    def test_presentation_has_map_and_slides(self):
        r = self.client.get("/apresentacao/")
        self.assertContains(r, 'data-uf="AL"')
        self.assertEqual(r.content.decode().count('class="slide '), Slide.objects.filter(is_active=True).count())


class LivePreviewTests(SeededTestCase):
    def setUp(self):
        self.client.force_login(self.admin)

    def _form_data(self, url):
        """Extrai os dados iniciais do formulário do admin (campos + management forms)."""
        from html.parser import HTMLParser

        class P(HTMLParser):
            def __init__(s):
                super().__init__()
                s.data, s.ta, s.sel = {}, None, None

            def handle_starttag(s, tag, attrs):
                a = dict(attrs)
                if tag == "input" and a.get("name") and a.get("type") not in ("file", "submit", "button"):
                    if a.get("type") == "checkbox":
                        if "checked" in a:
                            s.data[a["name"]] = "on"
                    else:
                        s.data[a["name"]] = a.get("value", "")
                elif tag == "textarea" and a.get("name"):
                    s.ta = a["name"]
                    s.data[s.ta] = ""
                elif tag == "select" and a.get("name"):
                    s.sel = a["name"]
                    s.data.setdefault(s.sel, "")
                elif tag == "option" and s.sel and "selected" in a:
                    s.data[s.sel] = a.get("value", "")

            def handle_endtag(s, tag):
                if tag == "textarea":
                    s.ta = None
                if tag == "select":
                    s.sel = None

            def handle_data(s, d):
                if s.ta:
                    s.data[s.ta] += d

        p = P()
        p.feed(self.client.get(url).content.decode())
        p.data = {k: v for k, v in p.data.items() if "__prefix__" not in k}
        return p.data

    def test_preview_renders_unsaved_changes_and_rolls_back(self):
        url = reverse("admin:core_homepage_change", args=[1])
        data = self._form_data(url)
        data["hero_title"] = "Título de pré-visualização XYZ"
        r = self.client.post(reverse("admin:core_homepage_preview", args=[1]), data)
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "pré-visualização")
        self.assertContains(r, "XYZ")
        self.assertNotEqual(HomePage.load().hero_title, data["hero_title"])

    def test_preview_inline_changes(self):
        project = Project.objects.get(slug="mais-acao")
        url = reverse("admin:projects_project_change", args=[project.pk])
        data = self._form_data(url)
        key = next(k for k, v in data.items() if k.endswith("-title") and v.startswith("Capacitações"))
        data[key] = "Programa Inline Editado"
        r = self.client.post(reverse("admin:projects_project_preview", args=[project.pk]), data)
        self.assertContains(r, "Programa Inline Editado")
        self.assertFalse(project.items.filter(title="Programa Inline Editado").exists())

    def test_preview_add_view(self):
        url = reverse("admin:news_post_add")
        data = self._form_data(url)
        data.update({"title": "Notícia rascunho de teste", "slug": "noticia-rascunho-teste",
                     "body": "Corpo **em markdown**.", "published_at_0": "01/12/2026",
                     "published_at_1": "10:00:00", "is_published": "on"})
        r = self.client.post(reverse("admin:news_post_preview_add"), data)
        self.assertContains(r, "Notícia rascunho de teste")
        self.assertContains(r, "<strong>em markdown</strong>")
        self.assertFalse(Post.objects.filter(slug="noticia-rascunho-teste").exists())

    def test_preview_reports_errors(self):
        url = reverse("admin:core_homepage_change", args=[1])
        data = self._form_data(url)
        data["hero_title"] = ""
        r = self.client.post(reverse("admin:core_homepage_preview", args=[1]), data)
        self.assertContains(r, "Corrija os campos")

    def test_preview_requires_staff(self):
        self.client.logout()
        r = self.client.post(reverse("admin:core_homepage_preview", args=[1]), {})
        self.assertEqual(r.status_code, 302)

    def test_admin_changelists(self):
        for name in ["core_sitesettings", "core_homepage", "core_institutional", "core_page",
                     "core_menuitem", "core_boardmember", "core_location", "core_stat",
                     "projects_project", "projects_system", "news_post", "news_category",
                     "core_contactmessage", "core_subscriber", "transparency_transparencypage",
                     "transparency_document", "transparency_documentgroup", "transparency_notice",
                     "transparency_municipality", "presentation_presentation", "presentation_slide"]:
            with self.subTest(name=name):
                r = self.client.get(reverse(f"admin:{name}_changelist"), follow=True)
                self.assertEqual(r.status_code, 200)

    def test_slide_preview_opens_on_edited_slide(self):
        slide = Slide.objects.get(kind="map")
        data = self._form_data(reverse("admin:presentation_slide_change", args=[slide.pk]))
        data["title"] = "Mapa editado ao vivo"
        r = self.client.post(reverse("admin:presentation_slide_preview", args=[slide.pk]), data)
        self.assertContains(r, f'data-start="{slide.pk}"')
        self.assertContains(r, "Mapa editado ao vivo")
        self.assertNotEqual(Slide.objects.get(pk=slide.pk).title, "Mapa editado ao vivo")
