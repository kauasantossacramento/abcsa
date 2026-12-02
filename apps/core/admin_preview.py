"""Pré-visualização ao vivo para o painel administrativo.

Como funciona
-------------
1. O script `static/admin/live-preview.js` envia (POST) o formulário de edição —
   incluindo os inlines — para `<admin da model>/<id>/preview/` sempre que algo
   muda (com debounce).
2. Este mixin executa o mesmo fluxo de salvamento do admin (form + formsets)
   **dentro de uma transação**, renderiza a página pública correspondente
   (`get_absolute_url` do objeto) com a view real do site e então **desfaz a
   transação** (rollback). Nada é persistido.
3. O HTML resultante é devolvido e exibido num iframe lado a lado com o
   formulário — reproduzindo o site exatamente como ficará após salvar.

Arquivos enviados durante a pré-visualização são gravados em
`media/_preview/` e limpos periodicamente.
"""
from __future__ import annotations

import shutil
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.admin.utils import unquote
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.forms.formsets import all_valid
from django.http import HttpResponse, HttpResponseBadRequest
from django.test import RequestFactory
from django.urls import Resolver404, path, resolve
from django.utils.html import escape


class _Rollback(Exception):
    pass


def _cleanup_preview_media(max_age=3600):
    root = Path(settings.MEDIA_ROOT) / "_preview"
    if not root.exists():
        return
    now = time.time()
    for p in root.iterdir():
        try:
            if now - p.stat().st_mtime > max_age:
                shutil.rmtree(p) if p.is_dir() else p.unlink()
        except OSError:
            pass


class LivePreviewMixin:
    """Adiciona a rota `preview/` e o botão de pré-visualização ao admin."""

    live_preview = True
    #: caminho público alternativo quando o objeto não tem get_absolute_url
    preview_path: str | None = None

    def get_urls(self):
        info = self.opts.app_label, self.opts.model_name
        urls = [
            path("preview/", self.admin_site.admin_view(self.preview_view),
                 name="%s_%s_preview_add" % info),
            path("<path:object_id>/preview/", self.admin_site.admin_view(self.preview_view),
                 name="%s_%s_preview" % info),
        ]
        return urls + super().get_urls()

    # -- helpers ---------------------------------------------------------
    def get_preview_url(self, obj) -> str:
        url = None
        if hasattr(obj, "get_absolute_url"):
            try:
                url = obj.get_absolute_url()
            except Exception:  # objeto ainda sem slug etc.
                url = None
        return url or self.preview_path or "/"

    def render_public(self, request, url):
        parts = urlsplit(url)
        try:
            match = resolve(parts.path)
        except Resolver404:
            match = resolve("/")
        rf = RequestFactory()
        sub = rf.get(parts.path, data=dict(p.split("=", 1) for p in parts.query.split("&") if "=" in p))
        sub.user = request.user
        sub.session = request.session
        sub.is_preview = True
        sub.META["HTTP_HOST"] = request.get_host()
        response = match.func(sub, *match.args, **match.kwargs)
        if hasattr(response, "render"):
            response.render()
        return response, parts.fragment

    def render_errors(self, form, formsets):
        items = []
        for field, errs in form.errors.items():
            label = form.fields[field].label if field in form.fields else "Geral"
            items.append(f"<li><b>{escape(label)}</b>: {escape(' '.join(errs))}</li>")
        for fs in formsets:
            for i, errs in enumerate(fs.errors):
                for field, e in errs.items():
                    items.append(f"<li><b>{escape(fs.prefix)} #{i + 1} · {escape(field)}</b>: "
                                 f"{escape(' '.join(e))}</li>")
            for e in fs.non_form_errors():
                items.append(f"<li>{escape(e)}</li>")
        return HttpResponse(
            "<!doctype html><meta charset=utf-8><body style='font:15px system-ui;padding:32px;"
            "color:#3B3F75;background:#F6F7FB'><h2 style='margin-top:0'>Corrija os campos para "
            "visualizar</h2><ul>" + "".join(items) + "</ul></body>",
            status=200,
        )

    # -- view ------------------------------------------------------------
    def preview_view(self, request, object_id=None):
        if request.method != "POST":
            return HttpResponseBadRequest("Use POST")
        obj = None
        if object_id:
            obj = self.get_object(request, unquote(object_id))
            if obj is None or not self.has_change_permission(request, obj):
                raise PermissionDenied
        elif not self.has_add_permission(request):
            raise PermissionDenied

        _cleanup_preview_media()
        change = obj is not None
        # uploads da pré-visualização vão para media/_preview
        storage_patch = _PreviewUploads()
        html, fragment, status = None, "", 200
        try:
            with storage_patch, transaction.atomic():
                ModelForm = self.get_form(request, obj, change=change)
                form = ModelForm(request.POST, request.FILES, instance=obj)
                form_valid = form.is_valid()
                new_obj = self.save_form(request, form, change=change) if form_valid else form.instance
                formsets, _ = self._create_formsets(request, new_obj, change=change)
                if not (form_valid and all_valid(formsets)):
                    error_response = self.render_errors(form, formsets)
                    raise _Rollback(error_response)
                self.save_model(request, new_obj, form, change)
                self.save_related(request, form, formsets, change)
                url = self.get_preview_url(new_obj)
                response, fragment = self.render_public(request, url)
                html, status = response.content.decode(response.charset or "utf-8"), response.status_code
                raise _Rollback(None)
        except _Rollback as rb:
            if rb.args[0] is not None:
                return rb.args[0]
        if html is None:
            return HttpResponseBadRequest("Falha ao gerar a pré-visualização")
        out = HttpResponse(html, status=200 if status < 400 else status)
        out["X-Preview-Fragment"] = fragment
        return out

    class Media:
        js = ["admin/live-preview.js"]


_state = threading.local()


def _install_upload_redirect():
    """Instala (uma vez) um wrapper que desvia uploads apenas na thread em preview."""
    from django.db.models.fields.files import FileField
    if getattr(FileField.generate_filename, "_abcsa_preview", False):
        return
    original = FileField.generate_filename

    def generate_filename(field, instance, filename):
        name = original(field, instance, filename)
        if getattr(_state, "active", False):
            return f"_preview/{int(time.time())}/{name}"
        return name

    generate_filename._abcsa_preview = True
    FileField.generate_filename = generate_filename


class _PreviewUploads:
    def __enter__(self):
        _install_upload_redirect()
        _state.active = True
        return self

    def __exit__(self, *exc):
        _state.active = False
        return False
