/* Design options gallery — lightweight interactions (no libraries) */
(() => {
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // Reveal on scroll (+ per-card extras like the checklist)
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      const el = e.target;
      el.classList.add("in");
      $$(".checks li", el).forEach((li, i) => setTimeout(() => li.classList.add("is-done"), 500 + i * 260));
      io.unobserve(el);
    });
  }, { threshold: 0.18 });
  $$(".rv").forEach((el) => io.observe(el));

  // Typing effect
  $$(".typing").forEach((el, n) => {
    const text = el.dataset.text;
    if (reduce) { el.textContent = text; return; }
    let i = 0, dir = 1;
    const tick = () => {
      i += dir; el.textContent = text.slice(0, i);
      if (i === text.length) { dir = -1; return setTimeout(tick, 2600); }
      if (i === 0) { dir = 1; return setTimeout(tick, 500); }
      setTimeout(tick, dir > 0 ? 85 : 35);
    };
    setTimeout(tick, 900 + n * 300);
  });

  // Services 3: tabs (click + auto-advance every 6s)
  $$("[data-tabs]").forEach((root) => {
    const tabs = $$("[role=tab]", root), panels = $$(".s3-panel", root);
    let cur = 0, timer;
    const show = (i) => {
      cur = i;
      tabs.forEach((t, k) => { t.setAttribute("aria-selected", String(k === i)); const b = $(".s3-bar", t); b.style.animation = "none"; b.offsetWidth; b.style.animation = ""; });
      panels.forEach((p, k) => p.classList.toggle("is-active", k === i));
      clearTimeout(timer); timer = setTimeout(() => show((cur + 1) % tabs.length), 6000);
    };
    tabs.forEach((t, k) => t.addEventListener("click", () => show(k)));
    show(0);
  });

  // Services 4: arrows + drag to scroll
  $$("[data-drag]").forEach((track) => {
    const step = () => ($(".s4-card", track)?.offsetWidth || 400) + 22;
    $$("[data-s4]").forEach((b) => b.addEventListener("click", () => track.scrollBy({ left: step() * +b.dataset.s4, behavior: "smooth" })));
    let down = false, sx = 0, sl = 0, moved = false;
    track.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse") return; down = true; moved = false; sx = e.clientX; sl = track.scrollLeft; track.classList.add("is-drag"); });
    window.addEventListener("pointermove", (e) => { if (!down) return; const dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; track.scrollLeft = sl - dx; });
    window.addEventListener("pointerup", () => { down = false; track.classList.remove("is-drag"); });
    track.addEventListener("click", (e) => { if (moved) { e.preventDefault(); moved = false; } }, true);
  });

  // Services 5: on touch screens, first tap opens the row, second tap follows the link
  if (matchMedia("(hover: none)").matches) {
    $$(".s5-row").forEach((row) => row.addEventListener("click", (e) => {
      if (!row.classList.contains("is-open")) { e.preventDefault(); $$(".s5-row").forEach((r) => r.classList.remove("is-open")); row.classList.add("is-open"); }
    }));
  }

  // About 4: live clocks
  const clocks = $$(".clock"), texts = $$(".clock-txt");
  const parts = (tz) => {
    const p = new Intl.DateTimeFormat("en-GB", { timeZone: tz, hour: "numeric", minute: "numeric", second: "numeric", hour12: false }).formatToParts(new Date());
    const g = (t) => +p.find((x) => x.type === t).value;
    return { h: g("hour") % 24, m: g("minute"), s: g("second") };
  };
  const tickClocks = () => {
    clocks.forEach((c) => {
      const { h, m, s } = parts(c.dataset.tz);
      $(".h", c).style.transform = `rotate(${(h % 12) * 30 + m * 0.5}deg)`;
      $(".m", c).style.transform = `rotate(${m * 6 + s * 0.1}deg)`;
      $(".s", c).style.transform = `rotate(${s * 6}deg)`;
    });
    texts.forEach((t) => {
      t.textContent = new Intl.DateTimeFormat("en-AU", { timeZone: t.dataset.tz, hour: "numeric", minute: "2-digit", hour12: true }).format(new Date());
    });
  };
  if (clocks.length) { tickClocks(); setInterval(tickClocks, 1000); }


  // Problem 2: chat messages appear one by one when visible
  $$("[data-chat]").forEach((chat) => {
    const msgs = $$(".pr2-msg", chat), typing = $(".pr2-typing", chat);
    const run = () => {
      msgs.forEach((m) => m.classList.remove("show")); typing.classList.remove("show");
      const last = msgs.length - 1;
      msgs.slice(0, last).forEach((m, i) => setTimeout(() => m.classList.add("show"), 300 + i * 900));
      setTimeout(() => typing.classList.add("show"), 300 + last * 900);
      setTimeout(() => { typing.classList.remove("show"); msgs[last].classList.add("show"); }, 300 + last * 900 + 1400);
    };
    new IntersectionObserver(([e], o) => { if (e.isIntersecting) { run(); o.disconnect(); } }, { threshold: 0.4 }).observe(chat);
  });

  // Problem 3: tap to flip on touch screens
  $$(".pr3-card").forEach((c) => c.addEventListener("click", () => c.classList.toggle("is-flipped")));

  // Problem 5: tick two to unlock
  $$("[data-quiz]").forEach((box) => {
    const boxes = $$("input", box), meter = $(".pr5-meter i", box);
    const update = () => {
      const n = boxes.filter((b) => b.checked).length;
      meter.style.width = (n / boxes.length) * 100 + "%";
      box.classList.toggle("is-done", n >= 2);
    };
    boxes.forEach((b) => b.addEventListener("change", update));
  });

  // Loaders: replay buttons, auto-replay every 6s, counters
  const countLoader = (root) => $$("[data-count-loader]", root).forEach((el) => {
    let n = 0; clearInterval(el._t);
    el._t = setInterval(() => { n = Math.min(100, n + Math.ceil(Math.random() * 9)); el.textContent = n + "%"; if (n >= 100) clearInterval(el._t); }, 45);
  });
  const replay = (cell) => {
    const ld = $(".ld", cell);
    const clone = ld.cloneNode(true);
    ld.replaceWith(clone);
    countLoader(clone);
  };
  $$(".ld-cell").forEach((cell) => {
    $(".ld-replay", cell).addEventListener("click", () => replay(cell));
    countLoader(cell);
    setInterval(() => { if (!document.hidden) replay(cell); }, 6000);
  });

  // Gallery nav: highlight current group
  const links = $$(".gnav__tabs a");
  const groups = links.map((a) => $(a.getAttribute("href")));
  const gio = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) links.forEach((a) => a.classList.toggle("is-active", a.getAttribute("href") === "#" + e.target.id));
  }), { rootMargin: "-40% 0px -55% 0px" });
  groups.forEach((g) => g && gio.observe(g));
})();
