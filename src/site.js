/* KRL launch: Dr Krishan Bir Chaudhary at the Pratyabartan Puja. */
(function () {
  "use strict";

  /* Films of this visit. Paste the organisers' links here when they arrive:
     Instagram reel or post URLs, Facebook video or post URLs. They play in place.
     Do not use the 2025 darshanarthi reels (@kosh_stories, @nigampvlogs, @youfindgo).
       { url: "https://www.instagram.com/reel/XXXXXXXXXXX/" },
       { url: "https://www.facebook.com/<page>/videos/<id>/" }, */
  var FILMS = [];

  var root = document.documentElement;
  var LANGS = ["en", "hi", "bn"];
  var STORE = "krl-launch-lang";
  var TITLES = {
    en: "Dr Krishan Bir Chaudhary at Munshir Bheri",
    hi: "मुंशीर भेड़ी में डॉ. कृष्ण बीर चौधरी",
    bn: "মুন্সির ভেড়িতে ড. কৃষ্ণবীর চৌধুরী"
  };
  var UI = {
    prev: { en: "Previous", hi: "पिछला", bn: "আগের" },
    next: { en: "Next", hi: "अगला", bn: "পরের" },
    pending: { en: "Link to come", hi: "लिंक आना है", bn: "লিঙ্ক আসবে" },
    film: { en: "Film of the visit", hi: "यात्रा की फ़िल्म", bn: "সফরের ভিডিও" }
  };
  var BN_DIGITS = "০১২৩৪৫৬৭৮৯";
  var AUTO_MS = 5500;
  var motionOK = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia("(pointer: fine)").matches;
  var narrow = window.matchMedia("(max-width: 640px)").matches;

  var lang = LANGS.indexOf(root.getAttribute("data-lang")) > -1 ? root.getAttribute("data-lang") : "en";

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function num(n) {
    var s = String(n);
    return lang === "bn" ? s.replace(/\d/g, function (d) { return BN_DIGITS[d]; }) : s;
  }
  function t(map) { return map[lang] || map.en; }
  function textFor(node, l) {
    var v = node.getAttribute("data-" + l);
    return v === null ? node.getAttribute("data-en") : v;
  }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function onFrame(fn) {
    var queued = false;
    return function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; fn(); });
    };
  }

  /* ------------------------------------------------------------ Ornaments */

  function mandalaSVG() {
    var s = '<svg viewBox="0 0 200 200" fill="none" stroke="currentColor" stroke-width="0.7">';
    [97, 90, 72, 52, 30, 12].forEach(function (r) { s += '<circle cx="100" cy="100" r="' + r + '"/>'; });
    for (var i = 0; i < 16; i++) s += '<ellipse cx="100" cy="58" rx="7" ry="20" transform="rotate(' + i * 22.5 + ' 100 100)"/>';
    for (i = 0; i < 8; i++) s += '<path d="M100 32 Q114 52 100 72 Q86 52 100 32Z" transform="rotate(' + (i * 45 + 22.5) + ' 100 100)"/>';
    for (i = 0; i < 36; i++) s += '<circle cx="100" cy="6.5" r="1.8" fill="currentColor" transform="rotate(' + i * 10 + ' 100 100)"/>';
    for (i = 0; i < 24; i++) s += '<path d="M100 18 L104 26 L100 34 L96 26Z" transform="rotate(' + i * 15 + ' 100 100)"/>';
    for (i = 0; i < 12; i++) s += '<circle cx="100" cy="82" r="4" transform="rotate(' + i * 30 + ' 100 100)"/>';
    return s + "</svg>";
  }

  function fillMarquees() {
    $$("[data-marquee]").forEach(function (track) {
      var text = track.getAttribute("data-text") || track.textContent.trim();
      track.setAttribute("data-text", text);
      track.textContent = "";
      for (var i = 0; i < 8; i++) track.appendChild(el("span", null, text));
    });
  }

  /* Falling marigold petals, drawn only while their section is on screen. */
  var PETAL_COLORS = ["#ffd60a", "#ffb703", "#ff006e", "#ff4d97", "#fff1a8", "#fb8500", "#ffffff"];
  function Petals(canvas) {
    var ctx = canvas.getContext("2d");
    var count = parseInt(canvas.getAttribute("data-petals"), 10) || 30;
    if (narrow) count = Math.round(count * 0.55);
    var w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    var parts = [], running = false, raf = 0;
    function size() {
      var r = canvas.getBoundingClientRect();
      w = r.width; h = r.height;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function make(initial) {
      return {
        x: Math.random() * w,
        y: initial ? Math.random() * h : -20 - Math.random() * 60,
        s: 5 + Math.random() * 9,
        vy: 0.35 + Math.random() * 0.9,
        sway: 0.6 + Math.random() * 1.6,
        ph: Math.random() * Math.PI * 2,
        rot: Math.random() * Math.PI * 2,
        vr: (Math.random() - 0.5) * 0.05,
        c: PETAL_COLORS[(Math.random() * PETAL_COLORS.length) | 0],
        dot: Math.random() < 0.25
      };
    }
    function frame() {
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < parts.length; i++) {
        var p = parts[i];
        p.ph += 0.018;
        p.y += p.vy;
        p.x += Math.sin(p.ph) * p.sway * 0.5;
        p.rot += p.vr;
        if (p.y > h + 30) parts[i] = make(false);
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.rot);
        ctx.fillStyle = p.c;
        ctx.globalAlpha = 0.85;
        ctx.beginPath();
        if (p.dot) ctx.arc(0, 0, p.s * 0.28, 0, Math.PI * 2);
        else ctx.ellipse(0, 0, p.s * 0.42, p.s, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
      raf = requestAnimationFrame(frame);
    }
    function start() { if (!running) { running = true; raf = requestAnimationFrame(frame); } }
    function stop() { running = false; cancelAnimationFrame(raf); }
    size();
    for (var i = 0; i < count; i++) parts.push(make(true));
    window.addEventListener("resize", onFrame(size));
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting && !document.hidden) start(); else stop(); });
    });
    io.observe(canvas);
    document.addEventListener("visibilitychange", function () { if (document.hidden) stop(); });
  }

  /* Confetti bursts, on a canvas laid over the page. */
  var confetti = null;
  function Confetti() {
    var c = el("canvas", "confetti");
    c.setAttribute("aria-hidden", "true");
    document.body.appendChild(c);
    var ctx = c.getContext("2d"), dpr = Math.min(window.devicePixelRatio || 1, 2), parts = [], running = false;
    function size() {
      c.width = innerWidth * dpr; c.height = innerHeight * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    size();
    window.addEventListener("resize", onFrame(size));
    function frame() {
      ctx.clearRect(0, 0, innerWidth, innerHeight);
      parts = parts.filter(function (p) { return p.life > 0; });
      parts.forEach(function (p) {
        p.vy += 0.18; p.vx *= 0.985; p.x += p.vx; p.y += p.vy; p.rot += p.vr; p.life -= 1;
        ctx.save();
        ctx.globalAlpha = Math.min(1, p.life / 30);
        ctx.translate(p.x, p.y);
        ctx.rotate(p.rot);
        ctx.fillStyle = p.c;
        if (p.round) { ctx.beginPath(); ctx.arc(0, 0, p.s / 2, 0, Math.PI * 2); ctx.fill(); }
        else ctx.fillRect(-p.s / 2, -p.s / 4, p.s, p.s / 2);
        ctx.restore();
      });
      if (parts.length) requestAnimationFrame(frame); else { running = false; ctx.clearRect(0, 0, innerWidth, innerHeight); }
    }
    return function burst(x, y, n, power) {
      if (!motionOK) return;
      for (var i = 0; i < n; i++) {
        var a = Math.random() * Math.PI * 2, sp = (0.4 + Math.random()) * power;
        parts.push({
          x: x, y: y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp - power * 0.6,
          s: 6 + Math.random() * 8, rot: Math.random() * 6, vr: (Math.random() - 0.5) * 0.3,
          c: PETAL_COLORS[(Math.random() * PETAL_COLORS.length) | 0], round: Math.random() < 0.3,
          life: 70 + Math.random() * 50
        });
      }
      if (!running) { running = true; requestAnimationFrame(frame); }
    };
  }

  /* ------------------------------------------------------------ Text in three languages */

  var charIndex = 0;
  function splitHeadline(node, text) {
    node.textContent = "";
    var words = text.split(/\s+/).filter(Boolean);
    words.forEach(function (word, i) {
      var w = el("span", "w");
      if (lang === "en") {
        Array.from(word).forEach(function (ch) {
          var c = el("span", "ch", ch);
          c.style.setProperty("--i", String(charIndex++));
          w.appendChild(c);
        });
        charIndex += 2;
      } else {
        // Letters in Devanagari and Bangla join; only whole words may move.
        w.className = "w w--whole";
        w.textContent = word;
        w.style.setProperty("--i", String(charIndex++));
      }
      node.appendChild(w);
      if (i < words.length - 1) node.appendChild(document.createTextNode(" "));
    });
  }

  // "17 October, evening" becomes a large numeral, the month, and the occasion.
  function splitDate(node, text) {
    var m = /^(\S+)\s+([^,]+),\s*(.+)$/.exec(text);
    node.textContent = "";
    node.appendChild(el("span", "sr-only", text));
    if (!m) { node.appendChild(document.createTextNode(text)); return; }
    var numeral = el("span", "occ-num", m[1]);
    var meta = el("span", "occ-meta");
    numeral.setAttribute("aria-hidden", "true");
    meta.setAttribute("aria-hidden", "true");
    meta.appendChild(el("span", "occ-month", m[2]));
    meta.appendChild(el("span", "occ-name", m[3]));
    node.appendChild(numeral);
    node.appendChild(meta);
  }

  // Paragraphs light up word by word. His name is set in the accent, printed clocks get a marker.
  var NAME_RE = { en: /^Chaudhary/, hi: /^चौधरी/, bn: /^চৌধুরী/ };
  var NAME_PARTS = { en: ["Dr", "Krishan", "Bir"], hi: ["डॉ.", "कृष्ण", "बीर"], bn: ["ড.", "কৃষ্ণবীর"] };
  var TIME_RE = /^\d{1,2}\.\d{2}[.,]?$|^[০-৯]{1,2}টা$/;
  function splitWords(node, text) {
    node.textContent = "";
    var tokens = text.split(/\s+/).filter(Boolean);
    var marks = tokens.map(function () { return ""; });
    tokens.forEach(function (tok, i) {
      if (NAME_RE[lang] && NAME_RE[lang].test(tok)) {
        marks[i] = "hl-name";
        for (var k = i - 1, parts = NAME_PARTS[lang]; k >= 0 && parts.indexOf(tokens[k]) > -1; k--) marks[k] = "hl-name";
      }
      if (TIME_RE.test(tok)) {
        marks[i] = "hl-time";
        var nx = tokens[i + 1] || "";
        if (/^[ap]\.m\.[,.]?$/.test(nx) || (/টা$/.test(tok) && /^[০-৯]/.test(nx))) marks[i + 1] = "hl-time";
      }
    });
    var spans = [];
    tokens.forEach(function (tok, i) {
      var s = el("span", "wr" + (marks[i] ? " " + marks[i] : ""), tok);
      spans.push(s);
      node.appendChild(s);
      if (i < tokens.length - 1) node.appendChild(document.createTextNode(" "));
    });
    node._words = spans;
    node._lit = 0;
    if (!motionOK) spans.forEach(function (s) { s.classList.add("on"); });
  }

  function applyText() {
    charIndex = 0;
    $$("[data-en]").forEach(function (node) {
      var text = textFor(node, lang);
      if (node.hasAttribute("data-words")) splitHeadline(node, text);
      else if (node.hasAttribute("data-date")) splitDate(node, text);
      else if (node.tagName === "P" && node.hasAttribute("data-reveal")) splitWords(node, text);
      else node.textContent = text;
    });
    $$("[data-aria-en]").forEach(function (node) {
      node.setAttribute("aria-label", node.getAttribute("data-aria-" + lang) || node.getAttribute("data-aria-en"));
    });
    var badge = $("[data-badge-text]");
    var kicker = $(".kicker");
    if (badge && kicker) {
      badge.textContent = kicker.textContent + " ✦ ";
      badge.parentNode.setAttribute("textLength", "472");
      badge.parentNode.setAttribute("lengthAdjust", "spacing");
    }
    $$("[data-count]").forEach(function (n) { n.textContent = num(n._value != null ? n._value : 0); });
  }

  /* ------------------------------------------------------------ Language switch */

  var langs = $(".langs");
  function placePill() {
    var on = $('[data-setlang][aria-pressed="true"]', langs);
    if (!on) return;
    langs.style.setProperty("--pill-x", on.offsetLeft + "px");
    langs.style.setProperty("--pill-w", on.offsetWidth + "px");
  }

  function readingAnchor() {
    var top = mast.offsetHeight + 20;
    var nodes = $$("main [data-en], main figure, main .reel");
    for (var i = 0; i < nodes.length; i++) {
      var r = nodes[i].getBoundingClientRect();
      if (r.bottom > top && r.height > 0) return { node: nodes[i], top: r.top };
    }
    return null;
  }

  function setLang(next, animate) {
    if (LANGS.indexOf(next) < 0) next = "en";
    var anchor = window.scrollY > 40 ? readingAnchor() : null;
    var doIt = function () {
      lang = next;
      root.lang = next;
      root.setAttribute("data-lang", next);
      document.title = TITLES[next];
      applyText();
      $$("[data-setlang]").forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-setlang") === next ? "true" : "false");
      });
      buildDateline();
      reels.forEach(function (r) { r.relabel(); });
      renderFilms();
      placePill();
      measureMast();
      if (anchor && anchor.node.isConnected) {
        var delta = anchor.node.getBoundingClientRect().top - anchor.top;
        if (Math.abs(delta) > 1) window.scrollBy({ top: delta, behavior: "instant" });
      }
      onScroll();
      root.classList.remove("lang-pending");
      try { localStorage.setItem(STORE, next); } catch (e) { /* private mode */ }
      try {
        var url = new URL(location.href);
        url.searchParams.set("lang", next);
        history.replaceState(history.state, "", url.pathname + url.search + url.hash);
      } catch (e) { /* ignore */ }
    };
    if (animate && motionOK) {
      root.classList.add("is-switching");
      setTimeout(function () {
        doIt();
        requestAnimationFrame(function () { root.classList.remove("is-switching"); });
      }, 170);
    } else {
      doIt();
    }
  }

  $$("[data-setlang]").forEach(function (b) {
    b.addEventListener("click", function () {
      var next = b.getAttribute("data-setlang");
      if (next !== lang) setLang(next, true);
    });
  });

  /* ------------------------------------------------------------ Header: dateline chips */

  var mast = $(".mast");
  var stops = $$("[data-stop]");
  var dateline = $(".dateline");
  var marker = $(".dateline-marker");
  var current = null;

  function measureMast() {
    root.style.setProperty("--mast-h", (mast.offsetHeight + 12) + "px");
  }

  function buildDateline() {
    var list = $("[data-dateline]");
    list.textContent = "";
    var groups = [];
    stops.forEach(function (sec) {
      var h = $("[data-date]", sec);
      var text = textFor(h, lang);
      var m = /^(.+?),\s*(.+)$/.exec(text);
      var date = m ? m[1] : "";
      var g = groups[groups.length - 1];
      if (!g || g.date !== date) { g = { date: date, items: [] }; groups.push(g); }
      g.items.push({ id: sec.id, name: m ? m[2] : text });
    });
    groups.forEach(function (g) {
      var day = el("li", "dl-day");
      day.appendChild(el("span", "dl-date", g.date));
      var ol = el("ol", "dl-stops");
      g.items.forEach(function (it) {
        var li = el("li");
        var a = el("a", null, it.name);
        a.href = "#" + it.id;
        a.setAttribute("data-stop-link", it.id);
        li.appendChild(a);
        ol.appendChild(li);
      });
      day.appendChild(ol);
      list.appendChild(day);
    });
    current = null;
  }

  function markCurrent(id) {
    if (id === current) return;
    current = id;
    $$("[data-stop-link]").forEach(function (a) {
      var on = a.getAttribute("data-stop-link") === id;
      a.classList.toggle("is-current", on);
      if (on) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
    });
    var a = id && $('[data-stop-link="' + id + '"]');
    if (!a) { marker.style.setProperty("--mo", "0"); return; }
    var nr = dateline.getBoundingClientRect(), ar = a.getBoundingClientRect();
    var x = ar.left - nr.left + dateline.scrollLeft;
    marker.style.setProperty("--mx", x + "px");
    marker.style.setProperty("--mw", ar.width + "px");
    marker.style.setProperty("--mo", "1");
    var left = x - 24, right = x + ar.width + 24;
    if (left < dateline.scrollLeft || right > dateline.scrollLeft + dateline.clientWidth) {
      dateline.scrollTo({ left: Math.max(0, left), behavior: motionOK ? "smooth" : "auto" });
    }
  }

  /* ------------------------------------------------------------ Scroll-driven motion */

  var headings = [];
  var readers = [];
  var chapterMandalas = [];
  var heroText = $(".hero-text");
  var heroPortrait = $(".hero-portrait");

  var onScroll = onFrame(function () {
    var vh = window.innerHeight, y = window.scrollY;
    mast.classList.toggle("is-scrolled", y > 30);

    var line = vh * 0.4, id = null;
    stops.forEach(function (sec) { if (sec.getBoundingClientRect().top <= line) id = sec.id; });
    markCurrent(id);

    // Words light up as the reading line passes; they stay lit.
    readers.forEach(function (p) {
      if (!p._words) return;
      var r = p.getBoundingClientRect();
      if (r.top > vh || r.bottom < 0) {
        if (r.bottom < 0 && p._lit < p._words.length) light(p, p._words.length);
        return;
      }
      var prog = clamp((vh * 0.92 - r.top) / (vh * 0.4 + r.height), 0, 1);
      light(p, Math.ceil(prog * p._words.length * 1.08));
    });

    if (!motionOK) return;
    if (y < vh * 1.2 && heroText) {
      heroText.style.transform = "translateY(" + (y * 0.22).toFixed(1) + "px)";
      heroText.style.opacity = String(clamp(1 - y / (vh * 0.9), 0, 1));
      if (heroPortrait) heroPortrait.style.transform = "translateY(" + (y * -0.08).toFixed(1) + "px)";
    }
    headings.forEach(function (n) {
      var r = n.getBoundingClientRect();
      if (r.bottom < -100 || r.top > vh + 100) return;
      var p = (r.top + r.height / 2 - vh / 2) / vh;
      n.style.setProperty("--para", (p * -40).toFixed(1) + "px");
    });
    chapterMandalas.forEach(function (m) { m.style.setProperty("--rot", (y * 0.04).toFixed(2) + "deg"); });
  });

  function light(p, n) {
    n = Math.min(n, p._words.length);
    if (n <= p._lit) return;
    for (var i = p._lit; i < n; i++) p._words[i].classList.add("on");
    p._lit = n;
  }

  function reveal(nodes, cb) {
    if (!("IntersectionObserver" in window) || !motionOK) {
      nodes.forEach(function (n) { n.classList.add("is-in"); if (cb) cb(n); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); if (cb) cb(e.target); }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.15 });
    nodes.forEach(function (n) { io.observe(n); });
  }

  /* Counters roll up when they come into view. */
  function countUp(node) {
    var target = node._target;
    if (!motionOK) { node._value = target; node.textContent = num(target); return; }
    var t0 = performance.now(), dur = 1600;
    (function step(now) {
      var k = clamp((now - t0) / dur, 0, 1);
      node._value = Math.round(target * (1 - Math.pow(1 - k, 3)));
      node.textContent = num(node._value);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }

  /* ------------------------------------------------------------ Tilt and cursor */

  function tilt(node) {
    if (!finePointer || !motionOK) return;
    var target = node.classList.contains("poster") ? $(".poster-sheet", node) : node;
    node.addEventListener("pointermove", function (e) {
      var r = node.getBoundingClientRect();
      var px = (e.clientX - r.left) / r.width - 0.5, py = (e.clientY - r.top) / r.height - 0.5;
      target.style.setProperty("--ry", (px * 12).toFixed(2) + "deg");
      target.style.setProperty("--rx", (py * -10).toFixed(2) + "deg");
    });
    node.addEventListener("pointerleave", function () {
      target.style.setProperty("--ry", "0deg");
      target.style.setProperty("--rx", "0deg");
    });
  }

  function cursorGlow() {
    if (!finePointer || !motionOK) return;
    var g = el("div", "cursor-glow");
    g.setAttribute("aria-hidden", "true");
    document.body.appendChild(g);
    var x = -100, y = -100, cx = -100, cy = -100;
    document.addEventListener("pointermove", function (e) {
      x = e.clientX; y = e.clientY;
      g.classList.add("is-on");
      g.classList.toggle("is-big", !!(e.target.closest && e.target.closest("a, button, .reel-track")));
    });
    document.addEventListener("pointerleave", function () { g.classList.remove("is-on"); });
    (function loop() {
      cx += (x - cx) * 0.22; cy += (y - cy) * 0.22;
      g.style.transform = "translate(" + cx.toFixed(1) + "px," + cy.toFixed(1) + "px)";
      requestAnimationFrame(loop);
    })();
  }

  /* ------------------------------------------------------------ Reels: cover flow, drag, auto-play */

  var ARROW_L = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';
  var ARROW_R = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>';

  var reels = [];
  var visibleReels = new Map();

  function Reel(node) {
    var track = $(".reel-track", node);
    var slides = $$(".slide", track);
    var bar = $(".reel-bar", node);
    var section = node.closest("section");
    var heading = section && $("[data-date]", section);
    var index = 0, seen = {}, target = null, targetTimer = 0;

    track.setAttribute("role", "region");
    track.setAttribute("aria-roledescription", "carousel");

    var prev = el("button", "reel-btn");
    var next = el("button", "reel-btn");
    prev.type = next.type = "button";
    prev.innerHTML = ARROW_L;
    next.innerHTML = ARROW_R;
    var ticks = el("div", "reel-ticks");
    ticks.setAttribute("aria-hidden", "true");
    var count = el("span", "reel-count");
    count.setAttribute("aria-live", "polite");
    var countNum = el("b");
    var countTotal = el("span");
    count.appendChild(countNum);
    count.appendChild(countTotal);

    slides.forEach(function (s, i) {
      s.setAttribute("role", "group");
      s.setAttribute("aria-roledescription", "slide");
      var tick = el("button", "reel-tick");
      tick.type = "button";
      tick.tabIndex = -1;
      tick.appendChild(el("i"));
      tick.addEventListener("click", function () { stopAuto(); go(i); });
      tick.querySelector("i").addEventListener("animationend", function () {
        if (i === index && node.classList.contains("is-auto")) go(index + 1 < slides.length ? index + 1 : 0);
      });
      ticks.appendChild(tick);
    });
    bar.textContent = "";
    bar.appendChild(prev);
    bar.appendChild(ticks);
    bar.appendChild(count);
    bar.appendChild(next);

    function slideLeft(i) {
      var s = slides[i];
      return s.offsetLeft - (track.clientWidth - s.offsetWidth) / 2;
    }
    function nearest() {
      var mid = track.scrollLeft + track.clientWidth / 2, best = 0, dist = Infinity;
      slides.forEach(function (s, i) {
        var d = Math.abs(s.offsetLeft + s.offsetWidth / 2 - mid);
        if (d < dist) { dist = d; best = i; }
      });
      return best;
    }
    function go(i) {
      i = clamp(i, 0, slides.length - 1);
      target = i;
      clearTimeout(targetTimer);
      targetTimer = setTimeout(function () { target = null; }, 900);
      track.scrollTo({ left: slideLeft(i), behavior: motionOK ? "smooth" : "auto" });
      setActive(i);
    }
    // Cover flow: each frame turns and shrinks with its distance from the centre.
    function flow() {
      if (!motionOK) return;
      var mid = track.scrollLeft + track.clientWidth / 2;
      slides.forEach(function (s) {
        var d = (s.offsetLeft + s.offsetWidth / 2 - mid) / (s.offsetWidth || 1);
        var a = clamp(d, -1.6, 1.6), ab = Math.abs(a);
        s.style.transform = "perspective(1500px) rotateY(" + (a * -34).toFixed(2) + "deg) scale(" + (1 - Math.min(ab, 1) * 0.18).toFixed(3) + ")";
        s.style.opacity = String(1 - Math.min(ab, 1.4) * 0.5);
        s.style.zIndex = String(100 - Math.round(ab * 10));
      });
    }
    function setActive(i, force) {
      if (i === index && !force) return;
      var changed = i !== index;
      index = i;
      seen[i] = true;
      slides.forEach(function (s, k) {
        var on = k === i;
        s.classList.toggle("is-active", on);
        s.setAttribute("aria-hidden", on ? "false" : "true");
        if (!on) { var v = $("video", s); if (v && !v.paused) v.pause(); }
      });
      $$(".reel-tick", ticks).forEach(function (tk, k) {
        tk.classList.toggle("is-active", k === i);
        tk.classList.toggle("is-seen", !!seen[k] && k !== i);
        if (k === i) { var f = $("i", tk); f.style.animation = "none"; void f.offsetWidth; f.style.animation = ""; }
      });
      prev.disabled = i === 0;
      next.disabled = i === slides.length - 1;
      countNum.textContent = num(i + 1);
      if (changed && motionOK) {
        countNum.classList.remove("flip");
        void countNum.offsetWidth;
        countNum.classList.add("flip");
      }
    }
    function relabel() {
      prev.setAttribute("aria-label", t(UI.prev));
      next.setAttribute("aria-label", t(UI.next));
      countTotal.textContent = " / " + num(slides.length);
      countNum.textContent = num(index + 1);
      var label = heading ? textFor(heading, lang) : "";
      if (label) track.setAttribute("aria-label", label);
      slides.forEach(function (s, k) { s.setAttribute("aria-label", num(k + 1) + " / " + num(slides.length)); });
    }
    function stopAuto() { node.classList.remove("is-auto"); }

    prev.addEventListener("click", function () { stopAuto(); go(index - 1); });
    next.addEventListener("click", function () { stopAuto(); go(index + 1); });
    track.addEventListener("scroll", onFrame(function () {
      flow();
      var n = nearest();
      if (target !== null) { if (n === target) target = null; else return; }
      setActive(n);
    }), { passive: true });
    track.addEventListener("keydown", function (e) {
      if (e.target.tagName === "VIDEO") return;
      var k = { ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: slides.length - 1 }[e.key];
      if (k === undefined) return;
      e.preventDefault(); stopAuto(); go(k);
    });
    track.addEventListener("touchstart", stopAuto, { passive: true });
    track.addEventListener("wheel", function (e) { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) stopAuto(); }, { passive: true });

    // Drag with a mouse.
    var drag = null;
    track.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0 || e.target.closest("video")) return;
      drag = { x: e.clientX, left: track.scrollLeft, moved: false };
      stopAuto();
    });
    window.addEventListener("pointermove", function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x;
      if (!drag.moved && Math.abs(dx) > 4) { drag.moved = true; track.classList.add("is-dragging"); }
      if (drag.moved) track.scrollLeft = drag.left - dx * 1.2;
    });
    window.addEventListener("pointerup", function () {
      if (!drag) return;
      var moved = drag.moved;
      drag = null;
      track.classList.remove("is-dragging");
      if (moved) go(nearest());
    });

    // Auto-play pauses on hover and while a clip is playing.
    node.addEventListener("pointerenter", function () { node.classList.add("is-paused"); });
    node.addEventListener("pointerleave", function () { node.classList.remove("is-paused"); });
    node.addEventListener("focusin", function () { node.classList.add("is-paused"); });
    node.addEventListener("focusout", function () { node.classList.remove("is-paused"); });
    $$("video", node).forEach(function (v) {
      v.addEventListener("play", stopAuto);
    });
    node.style.setProperty("--dur", AUTO_MS + "ms");
    if (motionOK) node.classList.add("is-auto");

    window.addEventListener("resize", onFrame(function () {
      track.scrollTo({ left: slideLeft(index), behavior: "auto" });
      flow();
    }));

    setActive(0, true);
    relabel();
    flow();

    return {
      node: node,
      go: function (d) { stopAuto(); go(index + d); },
      relabel: relabel,
      flow: flow
    };
  }

  document.addEventListener("keydown", function (e) {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    var a = document.activeElement;
    if (a && a !== document.body && a.closest && (a.closest(".reel-track") || /^(INPUT|TEXTAREA|SELECT|VIDEO|IFRAME)$/.test(a.tagName))) return;
    var best = null, ratio = 0.35;
    visibleReels.forEach(function (r, reel) { if (r > ratio) { ratio = r; best = reel; } });
    if (!best) return;
    e.preventDefault();
    best.go(e.key === "ArrowRight" ? 1 : -1);
  });

  document.addEventListener("play", function (e) {
    $$("video").forEach(function (v) { if (v !== e.target && !v.paused) v.pause(); });
  }, true);

  /* ------------------------------------------------------------ Films of this visit */

  var FILM_ICON = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="7" y="5" width="34" height="38" rx="7"/><path d="M20 17.5v13l11-6.5z" fill="currentColor" stroke="none"/></svg>';

  function embedSrc(raw) {
    var u;
    try { u = new URL(raw); } catch (e) { return null; }
    var host = u.hostname.replace(/^www\./, "").replace(/^m\./, "");
    if (host === "instagram.com") {
      var m = /^\/(reel|reels|p|tv)\/([A-Za-z0-9_-]+)/.exec(u.pathname);
      if (!m) return null;
      return { kind: "Instagram", src: "https://www.instagram.com/" + (m[1] === "reels" ? "reel" : m[1]) + "/" + m[2] + "/embed/" };
    }
    if (host === "facebook.com" || host === "fb.watch") {
      return { kind: "Facebook", src: "https://www.facebook.com/plugins/video.php?href=" + encodeURIComponent(raw) + "&show_text=false&width=320" };
    }
    return null;
  }

  function renderFilms() {
    var row = $("[data-films]");
    var note = $("[data-films-note]");
    if (!row) return;
    row.textContent = "";
    var films = FILMS.map(function (f) { return embedSrc(f.url); }).filter(Boolean);
    if (note) note.hidden = films.length > 0;
    if (films.length) {
      films.forEach(function (f) {
        var card = el("div", "film");
        var frame = el("iframe");
        frame.src = f.src;
        frame.loading = "lazy";
        frame.title = t(UI.film) + " · " + f.kind;
        frame.setAttribute("allow", "autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share");
        frame.setAttribute("allowfullscreen", "");
        card.appendChild(el("span", "film-tag", f.kind));
        card.appendChild(frame);
        row.appendChild(card);
      });
      return;
    }
    for (var i = 0; i < 3; i++) {
      var card = el("div", "film film--pending");
      card.innerHTML = FILM_ICON;
      card.appendChild(el("span", null, t(UI.pending)));
      row.appendChild(card);
    }
  }

  /* ------------------------------------------------------------ Start */

  function start() {
    $$("[data-mandala]").forEach(function (m) { m.innerHTML = mandalaSVG(); });
    stops.forEach(function (sec) {
      var m = el("div", "mandala mandala--chapter");
      m.setAttribute("aria-hidden", "true");
      m.innerHTML = mandalaSVG();
      sec.appendChild(m);
      chapterMandalas.push(m);
    });
    fillMarquees();

    var poster = $(".poster");
    if (poster) {
      [["✦", "-4%", "8%", "0s"], ["✦", "96%", "-6%", "0.8s"], ["✸", "92%", "70%", "1.5s"], ["✦", "2%", "78%", "2s"]].forEach(function (s) {
        var sp = el("span", "sparkle", s[0]);
        sp.setAttribute("aria-hidden", "true");
        sp.style.left = s[1]; sp.style.top = s[2]; sp.style.animationDelay = s[3];
        poster.appendChild(sp);
      });
    }

    // Photographs and films actually shown in the report, counted once each.
    var media = {};
    $$(".slide img, .slide video, .plate img").forEach(function (m) {
      if (!m.closest(".plate--letter")) media[m.getAttribute("src")] = 1;
    });
    $$("[data-count]").forEach(function (n) {
      var v = n.getAttribute("data-count");
      n._target = v === "media" ? Object.keys(media).length : parseInt(v, 10);
      n._value = 0;
    });

    reels = $$("[data-reel]").map(Reel);
    headings = $$(".occ-head");
    readers = $$("main p[data-reveal]");

    if ("IntersectionObserver" in window) {
      var ratios = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var r = reels.filter(function (x) { return x.node === e.target; })[0];
          if (!r) return;
          visibleReels.set(r, e.intersectionRatio);
          e.target.classList.toggle("is-visible", e.intersectionRatio > 0.5);
        });
      }, { threshold: [0, 0.25, 0.5, 0.75, 1] });
      reels.forEach(function (r) { ratios.observe(r.node); });
    }

    setLang(lang, false);

    $$(".roll li").forEach(function (li, i) { li.style.setProperty("--i", String(i)); });
    reveal($$(".plate[data-reveal], .poster[data-reveal], .occ-head, [data-reel], [data-reveal-pop]"));
    reveal($$("[data-count]"), countUp);
    reveal($$(".sheet"), function (sheet) {
      if (!confetti) return;
      setTimeout(function () {
        var r = sheet.getBoundingClientRect();
        confetti(r.left + r.width / 2, r.top + r.height / 2, 90, 9);
      }, 9 * 170 + 900);
    });

    if (motionOK && "IntersectionObserver" in window) $$("[data-petals]").forEach(Petals);
    if (motionOK) {
      confetti = Confetti();
      document.addEventListener("click", function (e) {
        if (e.target.closest("video, iframe, .reel-track")) return;
        confetti(e.clientX, e.clientY, 16, 5);
      });
    }
    $$("[data-tilt]").forEach(tilt);
    cursorGlow();

    $$("[data-to-top]").forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.preventDefault();
        window.scrollTo({ top: 0, behavior: motionOK ? "smooth" : "auto" });
      });
    });

    measureMast();
    placePill();
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onFrame(function () { measureMast(); placePill(); current = null; onScroll(); }));
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () {
      placePill(); measureMast(); current = null; onScroll();
      reels.forEach(function (r) { r.flow(); });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
