/* ABCSA — Pré-visualização ao vivo no painel administrativo.
 *
 * Em qualquer tela de edição (add/change) de um ModelAdmin com LivePreviewMixin,
 * adiciona um painel lateral com a página pública renderizada a partir dos dados
 * ainda NÃO salvos do formulário (incluindo inlines e uploads).
 */
(function () {
  "use strict";
  const m = location.pathname.match(/^(.*\/admin\/[^/]+\/[^/]+\/)(?:(.+)\/change|add)\/$/);
  if (!m) return;
  const previewUrl = m[2] ? `${m[1]}${m[2]}/preview/` : `${m[1]}preview/`;
  const STORE = "abcsa-lp";
  const state = (() => { try { return JSON.parse(localStorage.getItem(STORE)) || {}; } catch (e) { return {}; } })();
  const save = () => { try { localStorage.setItem(STORE, JSON.stringify(state)); } catch (e) { /* ignore */ } };
  state.width = state.width || 48;
  state.device = state.device || "desktop";

  function ready(fn) { document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", fn) : fn(); }

  ready(() => {
    const form = document.querySelector("form[id$='_form']") || document.querySelector("#content-main form, main form[enctype]");
    if (!form) return;
    const csrf = form.querySelector("[name=csrfmiddlewaretoken]");

    /* ---------------------------------------------------------- UI */
    const fab = document.createElement("button");
    fab.type = "button";
    fab.className = "lp-fab";
    fab.innerHTML = '<span class="material-symbols-outlined">visibility</span><span>Pré-visualizar</span>';
    document.body.appendChild(fab);

    const panel = document.createElement("aside");
    panel.className = "lp-panel";
    panel.innerHTML = `
      <div class="lp-resize" title="Arraste para redimensionar"></div>
      <header class="lp-bar">
        <div class="lp-title"><span class="lp-dot"></span><strong>Pré-visualização ao vivo</strong><small class="lp-status">aguardando…</small></div>
        <div class="lp-actions">
          <div class="lp-seg" role="group" aria-label="Dispositivo">
            <button type="button" data-device="desktop" title="Desktop (1440px)"><span class="material-symbols-outlined">desktop_windows</span></button>
            <button type="button" data-device="tablet" title="Tablet (820px)"><span class="material-symbols-outlined">tablet_mac</span></button>
            <button type="button" data-device="mobile" title="Celular (390px)"><span class="material-symbols-outlined">smartphone</span></button>
          </div>
          <button type="button" class="lp-btn" data-act="refresh" title="Atualizar agora"><span class="material-symbols-outlined">refresh</span></button>
          <button type="button" class="lp-btn" data-act="popout" title="Abrir em nova aba"><span class="material-symbols-outlined">open_in_new</span></button>
          <button type="button" class="lp-btn" data-act="close" title="Fechar"><span class="material-symbols-outlined">close</span></button>
        </div>
      </header>
      <div class="lp-stage"><div class="lp-frame-wrap"><iframe class="lp-frame" title="Pré-visualização" sandbox="allow-scripts allow-same-origin"></iframe></div><div class="lp-loading"><span></span></div></div>
      <footer class="lp-foot"><span class="material-symbols-outlined">info</span>As alterações aparecem aqui antes de salvar. Nada é publicado até você clicar em <b>Salvar</b>.</footer>`;
    document.body.appendChild(panel);

    const iframe = panel.querySelector(".lp-frame");
    const wrap = panel.querySelector(".lp-frame-wrap");
    const stage = panel.querySelector(".lp-stage");
    const status = panel.querySelector(".lp-status");
    let lastHtml = "", timer = null, ctrl = null, firstLoad = true, fragment = "";

    const DEVICES = { desktop: 1440, tablet: 820, mobile: 390 };
    function layout() {
      document.documentElement.style.setProperty("--lp-w", state.width + "vw");
      const vw = DEVICES[state.device];
      const avail = stage.clientWidth - 24;
      const scale = Math.min(1, avail / vw);
      wrap.style.width = vw + "px";
      wrap.style.height = (stage.clientHeight - 24) / scale + "px";
      wrap.style.transform = `scale(${scale})`;
      panel.querySelectorAll("[data-device]").forEach((b) => b.classList.toggle("is-on", b.dataset.device === state.device));
    }

    function open(on) {
      state.open = on; save();
      document.body.classList.toggle("lp-open", on);
      fab.classList.toggle("is-on", on);
      if (on) { layout(); refresh(); }
    }

    function setStatus(text, kind) {
      status.textContent = text;
      panel.dataset.state = kind || "";
    }

    /* ---------------------------------------------------------- render */
    async function refresh() {
      if (!state.open) return;
      if (ctrl) ctrl.abort();
      ctrl = new AbortController();
      panel.classList.add("is-loading");
      setStatus("atualizando…", "busy");
      // garante que editores ricos sincronizem seus textareas
      form.dispatchEvent(new Event("lp:beforesubmit"));
      const data = new FormData(form);
      try {
        const res = await fetch(previewUrl, {
          method: "POST", body: data, signal: ctrl.signal, credentials: "same-origin",
          headers: { "X-CSRFToken": csrf ? csrf.value : "", "X-Requested-With": "XMLHttpRequest" },
        });
        let html = await res.text();
        fragment = res.headers.get("X-Preview-Fragment") || fragment;
        if (!res.ok) setStatus(`erro ${res.status}`, "error");
        else setStatus("atualizado " + new Date().toLocaleTimeString("pt-BR"), "ok");
        if (html === lastHtml) { panel.classList.remove("is-loading"); return; }
        lastHtml = html;
        const y = (() => { try { return iframe.contentWindow.scrollY; } catch (e) { return 0; } })();
        html = html.replace(/<head>/i, '<head><base target="_blank">');
        iframe.onload = () => {
          panel.classList.remove("is-loading");
          try {
            const w = iframe.contentWindow;
            if (firstLoad && fragment) {
              const el = w.document.getElementById(fragment);
              if (el) w.scrollTo(0, el.getBoundingClientRect().top - 80);
            } else {
              w.scrollTo(0, y);
            }
            firstLoad = false;
          } catch (e) { /* ignore */ }
        };
        iframe.srcdoc = html;
      } catch (err) {
        if (err.name !== "AbortError") { setStatus("falha na conexão", "error"); panel.classList.remove("is-loading"); }
      }
    }
    const schedule = () => { clearTimeout(timer); setStatus("alterações pendentes…", "busy"); timer = setTimeout(refresh, 650); };

    /* ---------------------------------------------------------- events */
    fab.addEventListener("click", () => open(!state.open));
    panel.addEventListener("click", (e) => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.device) { state.device = b.dataset.device; save(); layout(); }
      if (b.dataset.act === "close") open(false);
      if (b.dataset.act === "refresh") { lastHtml = ""; refresh(); }
      if (b.dataset.act === "popout" && lastHtml) {
        const w = window.open("", "_blank");
        if (w) { w.document.open(); w.document.write(lastHtml.replace(/<head>/i, `<head><base href="${location.origin}/">`)); w.document.close(); }
      }
    });
    form.addEventListener("input", schedule);
    form.addEventListener("change", schedule);
    // inlines adicionados/removidos dinamicamente
    new MutationObserver(schedule).observe(form, { childList: true, subtree: true });
    window.addEventListener("resize", layout);

    const handle = panel.querySelector(".lp-resize");
    handle.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      handle.setPointerCapture(e.pointerId);
      document.body.classList.add("lp-dragging");
      const move = (ev) => { state.width = Math.max(28, Math.min(72, (1 - ev.clientX / innerWidth) * 100)); layout(); };
      const up = () => { handle.removeEventListener("pointermove", move); document.body.classList.remove("lp-dragging"); save(); };
      handle.addEventListener("pointermove", move);
      handle.addEventListener("pointerup", up, { once: true });
    });

    document.addEventListener("keydown", (e) => {
      if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key.toLowerCase() === "p") { e.preventDefault(); open(!state.open); }
    });

    if (state.open) open(true); else layout();
  });
})();
