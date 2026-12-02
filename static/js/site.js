/* ABCSA — interações e animações do site público (GSAP + ScrollTrigger + Lenis) */
(function () {
  "use strict";
  const html = document.documentElement;
  const isPreview = html.classList.contains("is-preview");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced) html.classList.add("reduced");
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));

  /* ---------------------------------------------------------------- header */
  const header = $(".header");
  const overlay = header && header.dataset.overlay === "1";
  let lastY = 0;
  function onScroll(y) {
    if (!header) return;
    const solid = !overlay || y > 40;
    header.classList.toggle("is-solid", solid);
    header.classList.toggle("is-overlay", overlay && !solid);
    const hide = y > 400 && y > lastY && !html.classList.contains("menu-open");
    header.classList.toggle("is-hidden", hide);
    lastY = y;
    const bar = $(".scroll-progress");
    if (bar) {
      const max = document.documentElement.scrollHeight - innerHeight;
      bar.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
    }
  }
  onScroll(window.scrollY);

  /* ---------------------------------------------------------------- mobile menu */
  const burger = $(".burger");
  if (burger) {
    burger.addEventListener("click", () => {
      const open = html.classList.toggle("menu-open");
      burger.setAttribute("aria-expanded", open);
      if (window.__lenis) open ? window.__lenis.stop() : window.__lenis.start();
    });
    $$(".mobile-menu a").forEach((a) => a.addEventListener("click", () => html.classList.remove("menu-open")));
  }

  /* ---------------------------------------------------------------- map interactions */
  $$("[data-map]").forEach((wrap) => {
    const pins = $$(".pin", wrap);
    const items = $$("[data-loc]", wrap.closest("section") || document);
    const activate = (id, on) => {
      pins.forEach((p) => p.classList.toggle("is-active", on && p.dataset.loc === id));
      items.forEach((i) => i.classList.toggle("is-active", on && i.dataset.loc === id));
    };
    [...pins, ...items].forEach((el) => {
      el.addEventListener("mouseenter", () => activate(el.dataset.loc, true));
      el.addEventListener("mouseleave", () => activate(el.dataset.loc, false));
    });
  });

  /* ---------------------------------------------------------------- counters (no-GSAP fallback) */
  const fmt = (n) => Math.round(n).toLocaleString("pt-BR");

  if (isPreview || reduced || !window.gsap) {
    $$("[data-reveal]").forEach((el) => el.classList.add("is-in"));
    $$("[data-count]").forEach((el) => (el.textContent = fmt(+el.dataset.count)));
    window.addEventListener("scroll", () => onScroll(window.scrollY), { passive: true });
    const pre = $(".preloader");
    if (pre) pre.remove();
    return;
  }

  /* ---------------------------------------------------------------- smooth scroll */
  gsap.registerPlugin(ScrollTrigger);
  if (window.SplitText) gsap.registerPlugin(SplitText);
  let lenis = null;
  if (window.Lenis) {
    lenis = new Lenis({ duration: 1.15, easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)), smoothWheel: true });
    window.__lenis = lenis;
    lenis.on("scroll", (e) => { ScrollTrigger.update(); onScroll(e.scroll); });
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    $$('a[href^="#"]').forEach((a) => a.addEventListener("click", (e) => {
      const t = $(a.getAttribute("href"));
      if (t) { e.preventDefault(); lenis.scrollTo(t, { offset: -90 }); }
    }));
  } else {
    window.addEventListener("scroll", () => onScroll(window.scrollY), { passive: true });
  }

  const ease = "expo.out";

  /* ---------------------------------------------------------------- intro */
  const intro = gsap.timeline({ defaults: { ease } });
  const pre = $(".preloader");
  if (pre) {
    intro.to(".preloader img", { scale: 1.15, opacity: 0, duration: .6, ease: "power2.in" }, .25)
         .to(pre, { clipPath: "inset(0 0 100% 0)", duration: .9, ease: "expo.inOut" }, "-=.1")
         .set(pre, { display: "none" });
  }
  const heroMedia = $(".hero__media img, .page-hero__media img");
  if (heroMedia) intro.fromTo(heroMedia, { scale: 1.25 }, { scale: 1, duration: 2.2 }, pre ? .7 : 0);
  $$("[data-split]").forEach((el, i) => {
    const words = $$(".w > span", el);
    if (words.length) {
      gsap.set(words, { yPercent: 110 });
      const anim = { yPercent: 0, duration: 1.3, stagger: .06, ease };
      if (el.closest(".hero, .page-hero")) intro.to(words, anim, (pre ? .95 : .15) + i * .1);
      else gsap.to(words, { ...anim, scrollTrigger: { trigger: el, start: "top 86%" } });
    }
  });
  const heroBits = $$(".hero [data-intro], .page-hero [data-intro]");
  if (heroBits.length) intro.from(heroBits, { y: 40, opacity: 0, duration: 1.2, stagger: .1 }, pre ? 1.25 : .4);
  if ($(".header")) intro.from(".header .container > *", { y: -30, opacity: 0, duration: 1, stagger: .08 }, pre ? 1.1 : .1);

  /* ---------------------------------------------------------------- reveals */
  ScrollTrigger.batch("[data-reveal]:not([data-reveal=stagger])", {
    start: "top 88%",
    onEnter: (els) => gsap.fromTo(els, { y: 50, opacity: 0 }, {
      y: 0, opacity: 1, duration: 1.2, stagger: .1, ease, onComplete: () => els.forEach((e) => e.classList.add("is-in")),
    }),
  });
  $$("[data-reveal=stagger]").forEach((group) => {
    gsap.set(group, { opacity: 1 });
    group.classList.add("is-in");
    gsap.from(group.children, {
      y: 60, opacity: 0, duration: 1.2, stagger: .09, ease,
      scrollTrigger: { trigger: group, start: "top 85%" },
    });
  });

  /* clip reveal for images */
  $$("[data-clip]").forEach((el) => {
    gsap.fromTo(el, { clipPath: "inset(18% 18% 18% 18% round 28px)" }, {
      clipPath: "inset(0% 0% 0% 0% round 22px)", duration: 1.6, ease,
      scrollTrigger: { trigger: el, start: "top 85%" },
    });
  });

  /* parallax */
  $$("[data-parallax]").forEach((el) => {
    const img = $("img", el) || el;
    gsap.fromTo(img, { yPercent: -7 }, {
      yPercent: 7, ease: "none",
      scrollTrigger: { trigger: el, start: "top bottom", end: "bottom top", scrub: true },
    });
  });
  const hm = $(".hero__media");
  if (hm) gsap.to(hm, { yPercent: 18, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });
  const ph = $(".page-hero__media");
  if (ph) gsap.to(ph, { yPercent: 22, ease: "none", scrollTrigger: { trigger: ".page-hero", start: "top top", end: "bottom top", scrub: true } });

  /* counters */
  $$("[data-count]").forEach((el) => {
    const target = +el.dataset.count;
    const o = { v: 0 };
    el.textContent = "0";
    gsap.to(o, {
      v: target, duration: 2.4, ease: "power3.out",
      onUpdate: () => (el.textContent = fmt(o.v)),
      scrollTrigger: { trigger: el, start: "top 90%" },
    });
  });

  /* ribbons drawing */
  $$(".draw path").forEach((p) => {
    const len = p.getTotalLength();
    gsap.set(p, { strokeDasharray: len, strokeDashoffset: len });
    gsap.to(p, { strokeDashoffset: 0, duration: 3, ease: "power2.inOut", delay: .6,
      scrollTrigger: { trigger: p.closest("section") || p, start: "top 80%" } });
  });

  /* map pins */
  $$("[data-map]").forEach((map) => {
    const tl = gsap.timeline({ scrollTrigger: { trigger: map, start: "top 75%" } });
    tl.from($$(".st", map), { opacity: 0, duration: .8, stagger: { each: .015, from: "random" } })
      .from($$(".st.is-on", map), { fill: "rgba(255,255,255,.06)", duration: 1 }, "-=.4")
      .from($$(".pin", map), { scale: 0, transformOrigin: "50% 50%", duration: .9, stagger: .08, ease: "back.out(2.5)" }, "-=.6");
  });

  /* marquee speed on scroll */
  const track = $(".marquee__track");
  if (track) {
    ScrollTrigger.create({
      trigger: ".marquee", start: "top bottom", end: "bottom top",
      onUpdate: (self) => gsap.to(track, { skewX: gsap.utils.clamp(-6, 6, self.getVelocity() / -300), duration: .4, overwrite: true }),
    });
  }

  /* magnetic buttons */
  if (matchMedia("(pointer: fine)").matches) {
    $$(".btn, .icon-btn, .socials a").forEach((b) => {
      const xTo = gsap.quickTo(b, "x", { duration: .6, ease: "elastic.out(1, .4)" });
      const yTo = gsap.quickTo(b, "y", { duration: .6, ease: "elastic.out(1, .4)" });
      b.addEventListener("mousemove", (e) => {
        const r = b.getBoundingClientRect();
        xTo((e.clientX - r.left - r.width / 2) * .25);
        yTo((e.clientY - r.top - r.height / 2) * .35);
      });
      b.addEventListener("mouseleave", () => { xTo(0); yTo(0); });
    });
    /* tilt on project cards */
    $$(".project-card, .post-card").forEach((c) => {
      c.addEventListener("mousemove", (e) => {
        const r = c.getBoundingClientRect();
        gsap.to(c, { rotateY: ((e.clientX - r.left) / r.width - .5) * 6, rotateX: -((e.clientY - r.top) / r.height - .5) * 6, transformPerspective: 900, duration: .6, ease: "power2.out" });
      });
      c.addEventListener("mouseleave", () => gsap.to(c, { rotateX: 0, rotateY: 0, duration: .8, ease: "power3.out" }));
    });
  }

  window.addEventListener("load", () => ScrollTrigger.refresh());
})();
