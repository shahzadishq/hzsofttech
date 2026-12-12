/* HZ Soft Tech — homepage interactions */
(() => {
  // ---- CONFIG -------------------------------------------------------------
  // RAO: put your WhatsApp number here, international format, digits only.
  // Example: "923001234567". Until it's set, WhatsApp buttons go to /contact/.
  const WHATSAPP_NUMBER = "";
  const WHATSAPP_TEXT = "Hi HZ Soft Tech, I'd like a free audit for my plumbing business.";
  // ------------------------------------------------------------------------

  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];

  // WhatsApp links
  $$("[data-whatsapp]").forEach((a) => {
    if (WHATSAPP_NUMBER) {
      a.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(WHATSAPP_TEXT)}`;
      a.target = "_blank";
      a.rel = "noopener";
    } else {
      a.href = "contact/";
    }
  });

  // Mobile menu
  const burger = $(".nav__burger");
  const mobileMenu = $(".mobile-menu");
  burger?.addEventListener("click", () => {
    const open = burger.getAttribute("aria-expanded") === "true";
    burger.setAttribute("aria-expanded", String(!open));
    burger.setAttribute("aria-label", open ? "Open menu" : "Close menu");
    mobileMenu.hidden = open;
  });
  $$(".mobile-menu a").forEach((a) => a.addEventListener("click", () => { mobileMenu.hidden = true; burger.setAttribute("aria-expanded", "false"); }));

  // Dropdown (click / keyboard)
  const dd = $(".dropdown");
  const ddBtn = $(".dropdown__toggle");
  ddBtn?.addEventListener("click", () => {
    const open = dd.classList.toggle("is-open");
    ddBtn.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("click", (e) => { if (dd && !dd.contains(e.target)) { dd.classList.remove("is-open"); ddBtn.setAttribute("aria-expanded", "false"); } });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && dd) { dd.classList.remove("is-open"); ddBtn.setAttribute("aria-expanded", "false"); } });

  // FAQ: one open at a time
  $$(".qa").forEach((d) => d.addEventListener("toggle", () => { if (d.open) $$(".qa").forEach((o) => o !== d && (o.open = false)); }));

  // Typing effect in the phone search bar
  const typing = $(".typing");
  if (typing) {
    const text = typing.dataset.text;
    if (reduce) typing.textContent = text;
    else {
      let i = 0, dir = 1;
      const tick = () => {
        i += dir;
        typing.textContent = text.slice(0, i);
        if (i === text.length) { dir = -1; return setTimeout(tick, 2600); }
        if (i === 0) { dir = 1; return setTimeout(tick, 500); }
        setTimeout(tick, dir > 0 ? 85 : 35);
      };
      setTimeout(tick, 1600);
    }
  }

  // Split text into words (keeps inline tags like <em>, <strong>)
  const splitWords = (el, cls) => {
    const walk = (node) => {
      [...node.childNodes].forEach((n) => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach((part) => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            const w = document.createElement("span");
            w.className = cls;
            if (cls === "word") { const inner = document.createElement("span"); inner.textContent = part; w.appendChild(inner); }
            else w.textContent = part;
            frag.appendChild(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1) walk(n);
      });
    };
    walk(el);
  };

  // Live Pakistan / Perth clocks (About section)
  const clocks = $$(".clock"), clockTexts = $$(".clock-txt");
  const tzParts = (tz) => {
    const p = new Intl.DateTimeFormat("en-GB", { timeZone: tz, hour: "numeric", minute: "numeric", second: "numeric", hour12: false }).formatToParts(new Date());
    const g = (t) => +p.find((x) => x.type === t).value;
    return { h: g("hour") % 24, m: g("minute"), s: g("second") };
  };
  const tickClocks = () => {
    clocks.forEach((c) => {
      const { h, m, s } = tzParts(c.dataset.tz);
      $(".h", c).style.transform = `rotate(${(h % 12) * 30 + m * 0.5}deg)`;
      $(".m", c).style.transform = `rotate(${m * 6 + s * 0.1}deg)`;
      $(".s", c).style.transform = `rotate(${s * 6}deg)`;
    });
    clockTexts.forEach((t) => (t.textContent = new Intl.DateTimeFormat("en-AU", { timeZone: t.dataset.tz, hour: "numeric", minute: "2-digit", hour12: true }).format(new Date())));
  };
  if (clocks.length) { tickClocks(); setInterval(tickClocks, 1000); }

  const hideLoader = () => $(".loader")?.classList.add("is-done");

  // Flowing lines canvas in the hero ("water + data flow")
  const flow = () => {
    const c = $(".hero__flow");
    if (!c || reduce) return;
    const ctx = c.getContext("2d");
    let w, h, dpr, t = 0, visible = true;
    const resize = () => {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = c.offsetWidth; h = c.offsetHeight;
      c.width = w * dpr; c.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize(); window.addEventListener("resize", resize);
    new IntersectionObserver(([e]) => (visible = e.isIntersecting)).observe(c);
    const lines = 14;
    const draw = () => {
      requestAnimationFrame(draw);
      if (!visible) return;
      t += 0.004;
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < lines; i++) {
        const p = i / lines;
        const grad = ctx.createLinearGradient(0, 0, w, 0);
        const a = 0.05 + p * 0.12;
        grad.addColorStop(0, `rgba(39,50,106,0)`);
        grad.addColorStop(0.5, i % 4 === 0 ? `rgba(251,76,47,${a + 0.08})` : `rgba(90,110,210,${a})`);
        grad.addColorStop(1, `rgba(39,50,106,0)`);
        ctx.strokeStyle = grad; ctx.lineWidth = i % 4 === 0 ? 1.4 : 1;
        ctx.beginPath();
        for (let x = 0; x <= w; x += 12) {
          const y = h * (0.55 + p * 0.35) +
            Math.sin(x * 0.0035 + t * 2 + i * 0.5) * (40 + p * 50) +
            Math.sin(x * 0.009 - t * 3 + i) * 12;
          x === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    };
    draw();
  };

  // Count-up numbers
  const countUp = (el) => {
    const end = +el.dataset.count;
    if (reduce || !window.gsap) { el.textContent = end; return; }
    const o = { v: 0 };
    gsap.to(o, { v: end, duration: 1.8, ease: "power3.out", onUpdate: () => (el.textContent = Math.round(o.v)) });
  };

  // Pointer effects
  const pointerFx = () => {
    if (!finePointer || reduce) return;
    const glow = $(".cursor-glow");
    let gx = 0, gy = 0, tx = 0, ty = 0;
    window.addEventListener("pointermove", (e) => { tx = e.clientX; ty = e.clientY; }, { passive: true });
    (function loop() { gx += (tx - gx) * 0.12; gy += (ty - gy) * 0.12; if (glow) glow.style.transform = `translate(${gx - 260}px, ${gy - 260}px)`; requestAnimationFrame(loop); })();

    // Custom cursor: dot follows instantly, ring trails; grows on links, labels on cards
    const cur = $(".cursor"), dot = $(".cursor__dot"), ring = $(".cursor__ring"), label = $(".cursor__ring em");
    if (cur) {
      document.documentElement.classList.add("has-cursor");
      let rx = innerWidth / 2, ry = innerHeight / 2;
      window.addEventListener("pointermove", (e) => { dot.style.left = e.clientX + "px"; dot.style.top = e.clientY + "px"; }, { passive: true });
      (function ringLoop() {
        rx += (tx - rx) * 0.18; ry += (ty - ry) * 0.18;
        ring.style.left = rx + "px"; ring.style.top = ry + "px";
        requestAnimationFrame(ringLoop);
      })();
      document.addEventListener("pointerover", (e) => {
        const v = e.target.closest("[data-cursor]");
        const l = e.target.closest("a, button, summary");
        cur.classList.toggle("is-view", !!v);
        cur.classList.toggle("is-link", !v && !!l);
        if (v) label.textContent = v.dataset.cursor;
      });
      document.addEventListener("pointerleave", () => (cur.style.opacity = 0));
      document.addEventListener("pointerenter", () => (cur.style.opacity = 1));
    }

    // Magnetic buttons
    $$(".magnetic").forEach((el) => {
      el.addEventListener("pointermove", (e) => {
        const r = el.getBoundingClientRect();
        const x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
        el.style.transform = `translate(${x * 0.22}px, ${y * 0.3}px)`;
      });
      el.addEventListener("pointerleave", () => (el.style.transform = ""));
    });

    // Spotlight cards
    $$(".spotlight, .bento__card").forEach((el) => el.addEventListener("pointermove", (e) => {
      const r = el.getBoundingClientRect();
      el.style.setProperty("--mx", `${e.clientX - r.left}px`);
      el.style.setProperty("--my", `${e.clientY - r.top}px`);
    }));

    // Phone tilt
    const phone = $(".tilt"), visual = $(".hero__visual");
    if (phone && visual) {
      visual.addEventListener("pointermove", (e) => {
        const r = visual.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        phone.style.transform = `rotateY(${x * 14}deg) rotateX(${-y * 12}deg)`;
      });
      visual.addEventListener("pointerleave", () => (phone.style.transform = ""));
      phone.style.transition = "transform .6s cubic-bezier(.2,.8,.2,1)";
    }
  };

  // Nav state on scroll
  const navFx = () => {
    const nav = $(".nav");
    let last = 0;
    const bar = $(".scroll-progress span");
    const onScroll = () => {
      const y = window.scrollY;
      nav.classList.toggle("is-scrolled", y > 30);
      nav.classList.toggle("is-hidden", y > 500 && y > last && mobileMenu.hidden);
      last = y;
      const max = document.documentElement.scrollHeight - innerHeight;
      if (bar) bar.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  };

  // Fallback: no GSAP or reduced motion — show everything
  const showAll = () => {
    $$(".reveal-up, .reveal-card").forEach((el) => { el.style.opacity = 1; el.classList.add("is-in"); });
    $$(".scrub-text .w").forEach((w) => (w.style.opacity = 1));
    $$("[data-count]").forEach((el) => (el.textContent = el.dataset.count));
    $$(".step").forEach((s) => s.classList.add("is-active"));
    $$(".checks li").forEach((li) => li.classList.add("is-done"));
    const line = $(".steps__line span"); if (line) line.style.transform = "scaleY(1)";
  };

  const init = () => {
    navFx();
    flow();
    pointerFx();

    if (reduce || !window.gsap || !window.ScrollTrigger) {
      showAll();
      setTimeout(hideLoader, 300);
      return;
    }

    gsap.registerPlugin(ScrollTrigger);

    // Smooth scrolling
    if (window.Lenis) {
      const lenis = new Lenis({ duration: 1.15, smoothWheel: true });
      lenis.on("scroll", ScrollTrigger.update);
      gsap.ticker.add((time) => lenis.raf(time * 1000));
      gsap.ticker.lagSmoothing(0);
      $$('a[href^="#"]').forEach((a) => a.addEventListener("click", (e) => {
        const id = a.getAttribute("href");
        if (id.length > 1 && $(id)) { e.preventDefault(); lenis.scrollTo(id, { offset: -90 }); }
      }));
    }

    // Split headings
    $$(".split").forEach((el) => splitWords(el, "word"));
    $$(".scrub-text").forEach((el) => splitWords(el, "w"));

    // --- Hero intro timeline (runs after loader)
    const intro = gsap.timeline({ paused: true, defaults: { ease: "expo.out" } });
    intro
      .from(".nav__inner", { y: -30, opacity: 0, duration: 1 })
      .fromTo(".hero .eyebrow", { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: .9 }, "<.1")
      .from(".hero__title .word > span", { yPercent: 110, rotate: 4, duration: 1.2, stagger: .06 }, "<.1")
      .fromTo(".hero__sub, .hero__ctas", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 1, stagger: .12 }, "<.4")
      .from(".phone", { y: 80, rotateX: 20, opacity: 0, duration: 1.4 }, "<-.2")
      .from(".float-card", { scale: .6, opacity: 0, duration: 1, stagger: .15, ease: "back.out(1.6)" }, "<.5")
      .from(".rank--you", { y: 92, duration: 1.1, ease: "power3.inOut" }, "<.3")
      .from(".rank:not(.rank--you)", { y: -46, duration: 1.1, ease: "power3.inOut" }, "<")
      .from(".marquee", { opacity: 0, duration: 1 }, "<");

    // Floating cards bob forever
    $$(".float-card").forEach((c, i) => gsap.to(c, { y: i % 2 ? 12 : -12, duration: 2.6 + i * .4, repeat: -1, yoyo: true, ease: "sine.inOut", delay: 2 }));

    // Hero parallax on scroll
    gsap.to(".hero__visual", { yPercent: -14, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });
    gsap.to(".hero__copy", { yPercent: 10, opacity: .2, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });
    gsap.to(".hero__orb--a", { y: 200, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });

    // Section headings (split words)
    $$(".split").forEach((el) => {
      if (el.closest(".hero")) return;
      gsap.from(el.querySelectorAll(".word > span"), {
        yPercent: 110, rotate: 3, duration: 1.1, stagger: .045, ease: "expo.out",
        scrollTrigger: { trigger: el, start: "top 85%" },
      });
    });

    // Generic reveals
    $$(".reveal-up").forEach((el) => {
      if (el.closest(".hero")) return;
      gsap.fromTo(el, { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 1.1, ease: "expo.out", scrollTrigger: { trigger: el, start: "top 90%" } });
    });
    ScrollTrigger.batch(".reveal-card", {
      start: "top 88%",
      onEnter: (els) => gsap.fromTo(els, { y: 70, opacity: 0, scale: .97 }, {
        y: 0, opacity: 1, scale: 1, duration: 1.2, stagger: .12, ease: "expo.out",
        onStart() { els.forEach((e) => e.classList.add("is-in")); },
      }),
    });

    // Statement: words light up as you scroll
    $$(".scrub-text").forEach((el) => {
      gsap.to(el.querySelectorAll(".w"), {
        opacity: 1, stagger: .1, ease: "none",
        scrollTrigger: { trigger: el, start: "top 80%", end: "bottom 45%", scrub: true },
      });
    });

    // Counters
    $$("[data-count]").forEach((el) => ScrollTrigger.create({ trigger: el, start: "top 88%", once: true, onEnter: () => countUp(el) }));

    // Process: line draws, steps activate
    gsap.to(".steps__line span", { scaleY: 1, ease: "none", scrollTrigger: { trigger: ".steps", start: "top 65%", end: "bottom 60%", scrub: true } });
    $$(".step").forEach((s) => {
      ScrollTrigger.create({ trigger: s, start: "top 62%", onEnter: () => s.classList.add("is-active"), onLeaveBack: () => s.classList.remove("is-active") });
      gsap.from(s, { x: 60, opacity: 0, duration: 1.1, ease: "expo.out", scrollTrigger: { trigger: s, start: "top 85%" } });
    });

    gsap.to(".hero__inner", { scale: .94, ease: "none", scrollTrigger: { trigger: ".hero", start: "center top", end: "bottom top", scrub: true } });

    // Services bento: cards rise in, then each mini-illustration plays
    ScrollTrigger.batch(".bento__card", {
      start: "top 88%",
      onEnter: (els) => gsap.fromTo(els, { y: 80, opacity: 0 }, { y: 0, opacity: 1, duration: 1.2, stagger: .12, ease: "expo.out" }),
    });
    // Website card: the page "builds" block by block
    gsap.from(".browser .bw", { y: 24, opacity: 0, duration: .8, stagger: .12, ease: "power3.out",
      scrollTrigger: { trigger: ".browser", start: "top 85%" } });
    gsap.from(".browser__call", { scale: .6, opacity: 0, duration: .8, ease: "back.out(1.8)", delay: .2,
      scrollTrigger: { trigger: ".browser", start: "top 70%" } });
    // SEO card: the calls line draws upward
    const line = $(".chart__line");
    if (line) {
      const len = line.getTotalLength();
      gsap.set(line, { strokeDasharray: len, strokeDashoffset: len });
      const tl = gsap.timeline({ scrollTrigger: { trigger: ".chart", start: "top 85%" } });
      tl.to(line, { strokeDashoffset: 0, duration: 1.8, ease: "power2.inOut" })
        .from(".chart__area", { opacity: 0, duration: 1 }, "<.6")
        .from(".chart__dot", { scale: 0, transformOrigin: "center", duration: .6, ease: "back.out(3)" }, "-=.3");
    }
    // Care card: checklist ticks one by one
    const checks = $$(".checks li");
    ScrollTrigger.create({ trigger: ".checks", start: "top 85%", once: true,
      onEnter: () => checks.forEach((li, i) => setTimeout(() => li.classList.add("is-done"), 300 + i * 260)) });

    // Giant type rows slide in opposite directions with scroll (+ skew on fast scroll)
    const rows = $$(".bigtype__row");
    rows.forEach((row) => {
      const dir = +row.dataset.dir;
      gsap.fromTo(row, { xPercent: dir > 0 ? -25 : 0 }, { xPercent: dir > 0 ? 0 : -25, ease: "none", scrollTrigger: { trigger: ".bigtype", start: "top bottom", end: "bottom top", scrub: .6 } });
    });
    if (rows.length) {
      const skewTo = gsap.quickTo(rows, "skewX", { duration: .5, ease: "power3" });
      ScrollTrigger.create({ trigger: ".bigtype", start: "top bottom", end: "bottom top", onUpdate: (self) => skewTo(gsap.utils.clamp(-8, 8, self.getVelocity() / -300)) });
    }

    // Why table: rows slide in one by one, ticks pop
    gsap.from(".why__row:not(.why__row--head)", { x: 40, opacity: 0, duration: .9, stagger: .09, ease: "expo.out",
      scrollTrigger: { trigger: ".why__table", start: "top 78%" } });
    gsap.from(".why__row i.y", { scale: 0, duration: .6, stagger: .09, ease: "back.out(3)", delay: .3,
      scrollTrigger: { trigger: ".why__table", start: "top 78%" } });

    // Packages card opens from a clipped window
    gsap.fromTo(".pkg", { clipPath: "inset(10% 8% 10% 8% round 48px)", scale: .96 }, {
      clipPath: "inset(0% 0% 0% 0% round 32px)", scale: 1, ease: "none",
      scrollTrigger: { trigger: ".pkg", start: "top 95%", end: "top 35%", scrub: true },
    });
    gsap.from(".pkg > *:not(.pkg__glow)", { y: 30, opacity: 0, stagger: .08, duration: 1, ease: "expo.out", scrollTrigger: { trigger: ".pkg", start: "top 60%" } });

    // Stats: numbers rise in from below
    gsap.from(".stat", { y: 50, opacity: 0, stagger: .1, duration: 1.1, ease: "expo.out", scrollTrigger: { trigger: ".stats", start: "top 80%" } });

    // Packages glow breathes as it enters
    gsap.from(".pkg__glow", { scale: .4, opacity: 0, ease: "none", scrollTrigger: { trigger: ".pkg", start: "top 90%", end: "top 30%", scrub: true } });

    // CTA photo drifts slowly behind the overlay
    gsap.fromTo(".cta__bg img", { yPercent: -6 }, { yPercent: 6, ease: "none", scrollTrigger: { trigger: ".cta", start: "top bottom", end: "bottom top", scrub: true } });

    // CTA rings scale with scroll
    gsap.from(".cta__rings", { scale: .6, ease: "none", scrollTrigger: { trigger: ".cta", start: "top bottom", end: "center center", scrub: true } });

    // Start
    // Keep the loader up until the drop → logo → tagline sequence has played and the text can be read
    const MIN_LOADER = 3300;
    const start = () => { hideLoader(); setTimeout(() => intro.play(), 250); };
    const startWhenReady = () => setTimeout(start, Math.max(0, MIN_LOADER - performance.now()));
    if (document.readyState === "complete") startWhenReady();
    else window.addEventListener("load", startWhenReady);
    setTimeout(start, 5500); // safety
    let started = false; const _p = intro.play.bind(intro); intro.play = () => { if (!started) { started = true; _p(); ScrollTrigger.refresh(); } };
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
