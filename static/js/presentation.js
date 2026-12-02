/* ABCSA — motor da apresentação animada (GSAP) */
(function () {
  "use strict";
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const deck = $(".deck");
  const stage = $(".stage");
  const slides = $$(".slide");
  const dots = $$(".dots button");
  const counter = $(".chrome__count .cur");
  const bar = $(".progress span");
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const ease = "expo.out";
  const fmt = (n) => Math.round(n).toLocaleString("pt-BR");
  let index = -1, busy = false, playing = deck.dataset.autoplay === "1", playTimer = null, tourTimer = null;
  const interval = (+deck.dataset.interval || 9) * 1000;

  /* ------------------------------------------------ scale stage */
  function fit() {
    if (deck.classList.contains("is-grid")) { stage.style.transform = ""; return; }
    const s = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  }
  addEventListener("resize", fit);
  fit();

  /* ------------------------------------------------ background */
  const blobA = $(".bg__blob--a"), blobB = $(".bg__blob--b");
  function moveBg(i) {
    const r = (n) => gsap.utils.random(-n, n);
    gsap.to(blobA, { x: r(260), y: r(200), scale: gsap.utils.random(.8, 1.25), duration: 2.4, ease: "sine.inOut" });
    gsap.to(blobB, { x: r(260), y: r(200), scale: gsap.utils.random(.8, 1.25), duration: 2.4, ease: "sine.inOut" });
    gsap.to(".bg__ribbons", { x: (i % 2 ? -1 : 1) * 80, y: r(40), duration: 2.4, ease: "sine.inOut" });
  }

  /* ------------------------------------------------ enter animations */
  function enter(slide) {
    const tl = gsap.timeline({ defaults: { ease } });
    const bgimg = $(".slide__bgimg img", slide);
    if (bgimg) tl.fromTo(bgimg, { scale: 1.18 }, { scale: 1.02, duration: 9, ease: "none" }, 0);
    let t = .15;
    $$("[data-a]", slide).forEach((el) => {
      const kind = el.dataset.a;
      if (kind === "up") tl.fromTo(el, { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 1.2 }, t);
      else if (kind === "words") tl.fromTo($$(".w > span", el), { yPercent: 115 }, { yPercent: 0, duration: 1.3, stagger: .05 }, t);
      else if (kind === "pop") tl.fromTo(el, { scale: .3, rotate: -14, opacity: 0 }, { scale: 1, rotate: 0, opacity: 1, duration: 1.4, ease: "back.out(1.8)" }, t);
      else if (kind === "clip") tl.fromTo(el, { clipPath: "inset(20% 20% 20% 20% round 36px)", scale: 1.08 }, { clipPath: "inset(0% 0% 0% 0% round 36px)", scale: 1, duration: 1.6 }, t);
      else if (kind === "stagger") tl.fromTo(el.children, { y: 80, opacity: 0 }, { y: 0, opacity: 1, duration: 1.2, stagger: .09 }, t + .1);
      else if (kind === "draw") {
        const len = 1000;
        tl.fromTo(el, { strokeDasharray: len, strokeDashoffset: len }, { strokeDashoffset: 0, duration: 2, ease: "power2.inOut" }, t + .2);
      }
      t += .12;
    });
    // contadores
    $$("[data-count]", slide).forEach((el) => {
      const o = { v: 0 }, target = +el.dataset.count;
      tl.to(o, { v: target, duration: 2.2, ease: "power3.out", onUpdate: () => (el.textContent = fmt(o.v)) }, .5);
    });
    // anéis dos indicadores
    const rings = $$(".ring__fg", slide);
    if (rings.length) {
      const vals = $$(".bigstat [data-count]", slide).map((e) => +e.dataset.count);
      const max = Math.max(...vals, 1);
      rings.forEach((r, i) => {
        const frac = .25 + .7 * Math.log10(1 + vals[i]) / Math.log10(1 + max);
        tl.fromTo(r, { strokeDashoffset: 339.3 }, { strokeDashoffset: 339.3 * (1 - frac), duration: 2.2, ease: "power3.out" }, .5 + i * .1);
      });
    }
    if (slide.dataset.kind === "map") mapSequence(slide, tl);
    if (slide.dataset.kind === "cover" || slide.dataset.kind === "contact") {
      const logo = $(".cover__logo img", slide);
      if (logo) gsap.to(logo, { y: -12, duration: 2.6, repeat: -1, yoyo: true, ease: "sine.inOut", delay: 1.5 });
    }
    return tl;
  }

  /* ------------------------------------------------ map */
  let cam = null; // estado da "câmera" do mapa
  function setView(svg, v) {
    svg.setAttribute("viewBox", `${v.x} ${v.y} ${v.w} ${v.h}`);
    const k = v.w / (cam ? cam.base : v.w);
    $$(".mpin", svg).forEach((p) => p.setAttribute("transform", `scale(${k})`));
    $$(".uflabel", svg).forEach((l) => (l.style.fontSize = 9 * k + "px"));
  }
  function fly(svg, target, dur) {
    const from = { ...cam.view };
    return gsap.to(from, { ...target, duration: dur, ease: "power3.inOut",
      onUpdate: () => { cam.view = { ...from }; setView(svg, from); } });
  }
  function frame(svg, x0, y0, x1, y1, pad) {
    x0 -= pad; y0 -= pad; x1 += pad; y1 += pad;
    const box = svg.getBoundingClientRect();
    const ratio = (box.width || 1100) / (box.height || 900);
    let w = x1 - x0, h = y1 - y0;
    if (w / h < ratio) { const nw = h * ratio; x0 -= (nw - w) / 2; w = nw; } else { const nh = w / ratio; y0 -= (nh - h) / 2; h = nh; }
    return { x: x0, y: y0, w, h };
  }

  function mapSequence(slide, tl) {
    const svg = $(".bigmap svg", slide);
    const states = $$(".st", svg);
    const on = $$(".st.on", svg);
    const pins = $$(".mpin", svg);
    const labels = $$(".uflabel", svg);
    const full = svg.dataset.full.split(" ").map(Number);

    labels.forEach((lb) => {
      const b = $(`.st[data-uf="${lb.dataset.uf}"]`, svg).getBBox();
      lb.setAttribute("x", b.x + b.width / 2);
      lb.setAttribute("y", b.y + b.height / 2 + 3);
    });
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    on.forEach((st) => { const b = st.getBBox(); x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y); x1 = Math.max(x1, b.x + b.width); y1 = Math.max(y1, b.y + b.height); });
    const overview = frame(svg, x0, y0, x1, y1, 18);
    cam = { base: overview.w, view: { x: full[0], y: full[1], w: full[2], h: full[3] }, overview };
    setView(svg, cam.view);

    gsap.set(pins, { opacity: 0 });
    gsap.set(labels, { opacity: 0 });
    tl.fromTo(states, { opacity: 0 }, { opacity: 1, duration: .9, stagger: { each: .02, from: "random" } }, .2)
      .fromTo(on, { fill: "rgba(255,255,255,.07)" }, { fill: "url(#mg)", duration: .8, stagger: .15 }, 1)
      .add(() => fly(svg, overview, 2.2), 1.6)
      .to(labels, { opacity: .9, duration: .8, stagger: .15 }, 3.4)
      .fromTo(pins, { opacity: 0 }, { opacity: 1, duration: .6, stagger: .12 }, 3.6)
      .add(() => startTour(slide, svg, pins), 3.6 + pins.length * .12 + .4);
  }

  function startTour(slide, svg, pins) {
    stopTour();
    if (!pins.length) return;
    const card = $(".loccard", slide);
    const labels = $$(".uflabel", svg);
    let i = 0;
    const show = () => {
      const step = i % (pins.length + 1);
      i++;
      pins.forEach((p) => p.classList.remove("is-on"));
      if (step === pins.length) {
        fly(svg, cam.overview, 1.6);
        gsap.to(labels, { opacity: .9, duration: .6 });
        return;
      }
      const p = pins[step];
      const wrap = p.parentNode;
      p.classList.add("is-on");
      wrap.parentNode.appendChild(wrap);
      const x = +p.dataset.x, y = +p.dataset.y, r = p.classList.contains("sede") ? 60 : 42;
      fly(svg, frame(svg, x - r, y - r, x + r, y + r, 0), 1.4);
      gsap.to(labels, { opacity: 0, duration: .4 });
      const d = p.dataset;
      gsap.to(card, { opacity: 0, y: 10, duration: .25, onComplete: () => {
        $(".loccard__tag", card).textContent = `${d.kind} · ${d.area}`;
        $(".loccard__name", card).textContent = `${d.name}/${d.uf}`;
        $(".loccard__head", card).textContent = d.head;
        $(".loccard__desc", card).textContent = d.desc;
        $(".loccard__inst", card).textContent = d.inst;
        $(".loccard__metric", card).textContent = d.metric;
        gsap.to(card, { opacity: 1, y: 0, duration: .5, ease });
      } });
    };
    show();
    tourTimer = setInterval(show, 3000);
  }
  function stopTour() { if (tourTimer) clearInterval(tourTimer); tourTimer = null; }

  // pins: GSAP "y" em elementos SVG com transform existente — preservamos via wrapper
  $$(".mpin").forEach((p) => {
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.setAttribute("transform", p.getAttribute("transform"));
    p.removeAttribute("transform");
    p.parentNode.insertBefore(g, p);
    g.appendChild(p);
    g.classList.add("mpin-wrap");
  });

  /* ------------------------------------------------ navigation */
  let current = null;
  function go(i, dir) {
    i = (i + slides.length) % slides.length;
    if (i === index || busy) return;
    dir = dir || (i > index ? 1 : -1);
    const prev = slides[index];
    const next = slides[i];
    index = i;
    busy = true;
    stopTour();
    if (current) current.kill();
    deck.dataset.theme = next.classList.contains("theme-light") ? "light" : next.classList.contains("theme-green") ? "green" : next.classList.contains("theme-image") ? "image" : "dark";
    moveBg(i);
    if (prev) {
      gsap.to(prev, { opacity: 0, x: -120 * dir, filter: "blur(6px)", duration: .55, ease: "power2.in",
        onComplete: () => { prev.classList.remove("is-active"); gsap.set(prev, { clearProps: "x,filter" }); } });
    }
    gsap.set(next, { opacity: 0, x: 120 * dir, filter: "blur(6px)" });
    next.classList.add("is-active");
    gsap.to(next, { opacity: 1, x: 0, filter: "blur(0px)", duration: .9, ease, delay: prev ? .35 : 0,
      onStart: () => { current = enter(next); },
      onComplete: () => { busy = false; gsap.set(next, { clearProps: "filter" }); } });
    if (reduced) gsap.globalTimeline.timeScale(20);
    dots.forEach((d, k) => d.classList.toggle("is-on", k === i));
    if (counter) counter.textContent = String(i + 1).padStart(2, "0");
    if (bar && !playing) bar.style.width = ((i + 1) / slides.length) * 100 + "%";
    const notes = $(".notes", next);
    $(".notes-panel p").textContent = notes ? notes.textContent : "Sem notas para este slide.";
    try { history.replaceState(null, "", "#" + next.id); } catch (e) { /* srcdoc */ }
    if (playing) schedulePlay();
  }
  const nextSlide = () => go(index + 1, 1);
  const prevSlide = () => go(index - 1, -1);

  function schedulePlay() {
    clearTimeout(playTimer);
    if (!playing) return;
    const ms = slides[index].dataset.kind === "map" ? Math.max(interval, 14000) : interval;
    if (bar) {
      bar.parentNode.classList.add("is-playing");
      gsap.fromTo(bar, { width: "0%" }, { width: "100%", duration: ms / 1000, ease: "none" });
    }
    playTimer = setTimeout(() => { busy = false; nextSlide(); }, ms);
  }
  function setPlay(on) {
    playing = on;
    const b = $('[data-act="play"]');
    b.classList.toggle("is-on", on);
    $(".ms", b).textContent = on ? "pause" : "play_arrow";
    if (on) schedulePlay();
    else { clearTimeout(playTimer); if (bar) { gsap.killTweensOf(bar); bar.parentNode.classList.remove("is-playing"); bar.style.width = ((index + 1) / slides.length) * 100 + "%"; } }
  }

  function toggleGrid(on) {
    deck.classList.toggle("is-grid", on);
    fit();
    if (on) { stopTour(); gsap.set(slides, { opacity: 1, x: 0 }); }
    else { slides.forEach((s, k) => { if (k !== index) { s.classList.remove("is-active"); gsap.set(s, { opacity: 0 }); } }); }
  }

  /* ------------------------------------------------ input */
  addEventListener("keydown", (e) => {
    const k = e.key;
    if (["ArrowRight", "PageDown", " ", "Enter"].includes(k)) { e.preventDefault(); busy = false; nextSlide(); }
    else if (["ArrowLeft", "PageUp", "Backspace"].includes(k)) { e.preventDefault(); busy = false; prevSlide(); }
    else if (k === "Home") go(0, -1);
    else if (k === "End") go(slides.length - 1, 1);
    else if (k.toLowerCase() === "f") toggleFs();
    else if (k.toLowerCase() === "p") setPlay(!playing);
    else if (k.toLowerCase() === "o" || (k === "Escape" && deck.classList.contains("is-grid"))) toggleGrid(!deck.classList.contains("is-grid"));
    else if (k.toLowerCase() === "n") $(".notes-panel").hidden = !$(".notes-panel").hidden;
  });
  let wheelLock = 0;
  addEventListener("wheel", (e) => {
    if (deck.classList.contains("is-grid")) return;
    const now = Date.now();
    if (now - wheelLock < 1100 || Math.abs(e.deltaY) < 30) return;
    wheelLock = now; busy = false;
    e.deltaY > 0 ? nextSlide() : prevSlide();
  }, { passive: true });
  let tx = null;
  addEventListener("touchstart", (e) => { tx = e.touches[0].clientX; }, { passive: true });
  addEventListener("touchend", (e) => {
    if (tx === null) return;
    const dx = e.changedTouches[0].clientX - tx;
    if (Math.abs(dx) > 50) { busy = false; dx < 0 ? nextSlide() : prevSlide(); }
    tx = null;
  });
  slides.forEach((s, k) => s.addEventListener("click", () => { if (deck.classList.contains("is-grid")) { toggleGrid(false); busy = false; go(k); } }));
  dots.forEach((d) => d.addEventListener("click", () => { busy = false; go(+d.dataset.go); }));
  function toggleFs() {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen && document.documentElement.requestFullscreen().catch(() => {});
    else document.exitFullscreen();
  }
  $(".controls").addEventListener("click", (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    const a = b.dataset.act;
    busy = false;
    if (a === "next") nextSlide();
    if (a === "prev") prevSlide();
    if (a === "play") setPlay(!playing);
    if (a === "grid") toggleGrid(!deck.classList.contains("is-grid"));
    if (a === "notes") $(".notes-panel").hidden = !$(".notes-panel").hidden;
    if (a === "fs") toggleFs();
  });
  let uiTimer;
  const showUi = () => { deck.classList.add("show-ui"); clearTimeout(uiTimer); uiTimer = setTimeout(() => deck.classList.remove("show-ui"), 2600); };
  addEventListener("mousemove", showUi);
  addEventListener("touchstart", showUi, { passive: true });

  /* ------------------------------------------------ start */
  let start = 0;
  const want = deck.dataset.start || (location.hash || "").replace("#slide-", "");
  if (want) { const k = slides.findIndex((s) => s.dataset.id === want); if (k >= 0) start = k; }
  const begin = () => { go(start, 1); if (playing) setPlay(true); showUi(); };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(begin); else begin();
})();
