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
  var motionOK = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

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
  function onFrame(fn) {
    var queued = false;
    return function () {
      if (queued) return;
      queued = true;
      requestAnimationFrame(function () { queued = false; fn(); });
    };
  }

  /* ------------------------------------------------------------ Text in three languages */

  var wordIndex = 0;
  function splitWords(node, text) {
    node.textContent = "";
    text.split(/\s+/).filter(Boolean).forEach(function (word, i, all) {
      var outer = el("span", "w");
      var inner = el("span", null, word);
      inner.style.setProperty("--i", String(wordIndex++));
      outer.appendChild(inner);
      node.appendChild(outer);
      if (i < all.length - 1) node.appendChild(document.createTextNode(" "));
    });
  }

  // "17 October, evening" becomes a large numeral, the month, and the occasion.
  // The full heading stays readable to screen readers.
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

  function applyText() {
    wordIndex = 0;
    $$("[data-en]").forEach(function (node) {
      var text = textFor(node, lang);
      if (node.hasAttribute("data-words")) splitWords(node, text);
      else if (node.hasAttribute("data-date")) splitDate(node, text);
      else node.textContent = text;
    });
    $$("[data-aria-en]").forEach(function (node) {
      node.setAttribute("aria-label", node.getAttribute("data-aria-" + lang) || node.getAttribute("data-aria-en"));
    });
    if (!motionOK) $$(".w > span").forEach(function (s) { s.style.animation = "none"; s.style.transform = "none"; });
  }

  /* ------------------------------------------------------------ Language switch */

  var langs = $(".langs");
  function placePill() {
    var on = $('[data-setlang][aria-pressed="true"]', langs);
    if (!on) return;
    langs.style.setProperty("--pill-x", on.offsetLeft + "px");
    langs.style.setProperty("--pill-w", on.offsetWidth + "px");
  }

  // Keep the reader on the same paragraph when the text changes length.
  function readingAnchor() {
    var top = (parseFloat(getComputedStyle(root).getPropertyValue("--mast-h")) || 100) + 4;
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

  /* ------------------------------------------------------------ Masthead: dateline and progress */

  var mast = $(".mast");
  var stops = $$("[data-stop]");
  var dateline = $(".dateline");
  var marker = $(".dateline-marker");
  var progress = $(".mast-progress");
  var current = null;

  function measureMast() {
    root.style.setProperty("--mast-h", mast.offsetHeight + "px");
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
    marker.style.setProperty("--mx", a.offsetLeft + "px");
    marker.style.setProperty("--mw", a.offsetWidth + "px");
    marker.style.setProperty("--mo", "1");
    // Keep the current stop in view on narrow screens.
    var left = a.offsetLeft - 24, right = a.offsetLeft + a.offsetWidth + 24;
    if (left < dateline.scrollLeft || right > dateline.scrollLeft + dateline.clientWidth) {
      dateline.scrollTo({ left: Math.max(0, left), behavior: motionOK ? "smooth" : "auto" });
    }
  }

  var headings = [];
  var onScroll = onFrame(function () {
    var vh = window.innerHeight;
    var max = document.documentElement.scrollHeight - vh;
    progress.style.setProperty("--progress", String(max > 0 ? Math.min(1, window.scrollY / max) : 0));

    var line = vh * 0.38, id = null;
    stops.forEach(function (sec) { if (sec.getBoundingClientRect().top <= line) id = sec.id; });
    markCurrent(id);

    // A slight drift on the large date numerals.
    if (motionOK) {
      headings.forEach(function (n) {
        var r = n.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) return;
        var p = (r.top + r.height / 2 - vh / 2) / vh;
        n.style.setProperty("--para", (p * -26).toFixed(1) + "px");
      });
    }
  });

  /* ------------------------------------------------------------ Reveal on scroll */

  function reveal(nodes) {
    if (!("IntersectionObserver" in window) || !motionOK) {
      nodes.forEach(function (n) { n.classList.add("is-in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.12 });
    nodes.forEach(function (n) { io.observe(n); });
  }

  /* ------------------------------------------------------------ Reels */

  var ARROW_L = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>';
  var ARROW_R = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>';

  var reels = [];
  var visibleReels = new Map();

  function Reel(node) {
    var track = $(".reel-track", node);
    var slides = $$(".slide", track);
    var bar = $(".reel-bar", node);
    var section = node.closest("section");
    var heading = section && $("[data-date]", section);
    var index = 0;
    var seen = {};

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
      tick.addEventListener("click", function () { go(i); });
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
      i = Math.max(0, Math.min(slides.length - 1, i));
      track.scrollTo({ left: slideLeft(i), behavior: motionOK ? "smooth" : "auto" });
      setActive(i);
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
        if (!on) {
          var v = $("video", s);
          if (v && !v.paused) v.pause();
        }
      });
      $$(".reel-tick", ticks).forEach(function (tk, k) {
        tk.classList.toggle("is-active", k === i);
        tk.classList.toggle("is-seen", !!seen[k] && k !== i);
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

    prev.addEventListener("click", function () { go(index - 1); });
    next.addEventListener("click", function () { go(index + 1); });
    track.addEventListener("scroll", onFrame(function () { setActive(nearest()); }), { passive: true });
    track.addEventListener("keydown", function (e) {
      if (e.target.tagName === "VIDEO") return;
      if (e.key === "ArrowRight") { e.preventDefault(); go(index + 1); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); go(index - 1); }
      else if (e.key === "Home") { e.preventDefault(); go(0); }
      else if (e.key === "End") { e.preventDefault(); go(slides.length - 1); }
    });
    window.addEventListener("resize", onFrame(function () {
      track.scrollTo({ left: slideLeft(index), behavior: "auto" });
    }));

    setActive(0, true);
    relabel();

    return {
      node: node,
      go: function (d) { go(index + d); },
      relabel: relabel
    };
  }

  // Arrow keys move the reel that fills most of the screen, when nothing else has focus.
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

  // One clip at a time.
  document.addEventListener("play", function (e) {
    $$("video").forEach(function (v) { if (v !== e.target && !v.paused) v.pause(); });
  }, true);

  /* ------------------------------------------------------------ Films of this visit */

  var FILM_ICON = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="7" y="5" width="34" height="38" rx="5"/><path d="M20 17.5v13l11-6.5z" fill="currentColor" stroke="none"/></svg>';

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
        var tag = el("span", "film-tag", f.kind);
        var frame = el("iframe");
        frame.src = f.src;
        frame.loading = "lazy";
        frame.title = t(UI.film) + " · " + f.kind;
        frame.setAttribute("allow", "autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share");
        frame.setAttribute("allowfullscreen", "");
        card.appendChild(tag);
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
    reels = $$("[data-reel]").map(Reel);
    headings = $$(".occ-head");

    if ("IntersectionObserver" in window) {
      var ratios = new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          var r = reels.filter(function (x) { return x.node === e.target; })[0];
          if (r) visibleReels.set(r, e.intersectionRatio);
        });
      }, { threshold: [0, 0.25, 0.5, 0.75, 1] });
      reels.forEach(function (r) { ratios.observe(r.node); });
    }

    setLang(lang, false);

    $$(".roll li").forEach(function (li, i) { li.style.setProperty("--i", String(i)); });
    reveal($$("[data-reveal], .occ-head, [data-reel]"));

    measureMast();
    placePill();
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onFrame(function () { measureMast(); placePill(); current = null; onScroll(); }));
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { placePill(); measureMast(); current = null; onScroll(); });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
