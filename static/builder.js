/* Workout builder: a timeline like a video editor, fed from the whole library.
   - mouse: drag a card onto the timeline; drag blocks to reorder; drag one out to remove it
   - touch: press and hold, then drag
   - everywhere: the + button on a card adds it at the end
   The workout lives in the address (#w=slug~minutes,...) so it can be shared,
   and in this browser's storage so "Add to a workout" on a note page can append to it. */
(function () {
  "use strict";
  var LIB = JSON.parse(document.getElementById("library").textContent);
  // a rest block: not a note, adjustable by 30 seconds, as many as you like
  LIB.unshift({ id: "rest", t: "Rest", k: "rest", m: 1, th: "", mu: [], by: "" });
  var byId = {};
  LIB.forEach(function (i) { byId[i.id] = i; });
  // links made before notes had ids used their names: still understood
  LIB.forEach(function (i) { if (i.a && !byId[i.a]) byId[i.a] = i; });

  var PPM = 44;                 // pixels per minute on the timeline
  var MAX_MIN = 180;
  var plan = [];                // [{id, m}]
  var selected = -1;

  var $ = function (s) { return document.querySelector(s); };
  var timeline = $("#timeline"), track = $("#track"), ruler = $("#ruler"), empty = $("#tl-empty");
  var insp = $("#inspector"), lib = $("#lib"), q = $("#lib-q");
  var T = function (k, n, x) { return window.mbT ? window.mbT(k, n, x) : k; };
  var fold = function (s) { return (s || "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); };
  var KIND_KEY = { "rest": "b_rest", "warm-up": "warmup", "session": "session", "movement": "movement", "mobility": "mob_title", "stretching": "stretch", "flow": "flow" };

  function thumbSrc(it) { return it.th || ""; }
  function title(it) { return it.k === "rest" ? T("b_rest") : it.t; }
  function step(p) { return p.id === "rest" ? 0.5 : 1; }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- state <-> address and storage ---------- */
  function encode() {
    return plan.map(function (p) { return p.id + (p.m !== byId[p.id].m ? "~" + p.m : ""); }).join(",");
  }
  function decode(w) {
    return (w || "").split(",").map(function (tok) {
      var parts = tok.split("~"), it = byId[parts[0]];
      if (!it) return null;
      var m = parseFloat(parts[1]);
      if (it.id !== "rest") m = Math.round(m);
      return { id: it.id, m: m > 0 && m <= MAX_MIN ? m : it.m };
    }).filter(Boolean);
  }
  function hashParams() { return new URLSearchParams(location.hash.replace(/^#/, "")); }
  function save() {
    var w = encode();
    history.replaceState(null, "", location.pathname + location.search + (w ? "#w=" + w : ""));
    try { localStorage.setItem("workout", w); } catch (e) {}
  }
  function load() {
    var p = hashParams(), w = p.get("w"), add = p.get("add");
    if (w != null) plan = decode(w);
    else { try { plan = decode(localStorage.getItem("workout")); } catch (e) { plan = []; } }
    if (add && byId[add]) { plan.push({ id: add, m: byId[add].m }); selected = plan.length - 1; }
  }

  /* ---------- timeline ---------- */
  function minutesText(m) {
    if (m < 1) return Math.round(m * 60) + " s";
    if (m % 1) return Math.floor(m) + " min " + Math.round((m % 1) * 60);
    return m + " min";
  }
  function total() { return plan.reduce(function (s, p) { return s + p.m; }, 0); }

  function render() {
    Array.prototype.slice.call(track.querySelectorAll(".tl-block")).forEach(function (b) { b.remove(); });
    empty.hidden = plan.length > 0;
    plan.forEach(function (p, i) {
      var it = byId[p.id];
      var w = p.m * PPM;
      var b = el("div", "tl-block kind-" + it.k + (i === selected ? " selected" : "") + (w < 72 ? " narrow" : "") + (w < 36 ? " tiny" : ""));
      b.style.width = w + "px";
      b.dataset.index = i;
      b.tabIndex = 0;
      b.setAttribute("role", "button");
      b.setAttribute("aria-label", title(it) + ", " + minutesText(p.m));
      b.title = title(it) + " · " + minutesText(p.m);
      if (thumbSrc(it)) b.style.setProperty("--thumb", 'url("' + thumbSrc(it) + '")');
      b.appendChild(el("span", "tl-name", title(it)));
      b.appendChild(el("span", "tl-min", minutesText(p.m)));
      track.appendChild(b);
    });
    $("#b-total").textContent = minutesText(total());
    drawRuler();
    renderInspector();
    save();
  }

  function drawRuler() {
    ruler.innerHTML = "";
    var mins = Math.max(total() + 5, Math.ceil(timeline.clientWidth / PPM));
    ruler.style.width = mins * PPM + "px";
    for (var m = 0; m <= mins; m++) {
      var tick = el("span", "tick" + (m % 5 === 0 ? " major" : ""));
      tick.style.left = m * PPM + "px";
      if (m % 5 === 0) tick.appendChild(el("i", null, m + "′"));
      ruler.appendChild(tick);
    }
  }

  function renderInspector() {
    if (selected < 0 || selected >= plan.length) { insp.hidden = true; return; }
    var p = plan[selected], it = byId[p.id];
    insp.hidden = false;
    insp.className = "inspector kind-" + it.k;
    $("#insp-title").textContent = title(it);
    $("#insp-min").textContent = minutesText(p.m);
    $("#insp-open").hidden = it.k === "rest";
    $("#insp-open").href = "notes/" + it.id + ".html";
    $("#insp-minus").disabled = p.m <= step(p);
    $("#insp-left").disabled = selected === 0;
    $("#insp-right").disabled = selected === plan.length - 1;
  }

  function select(i) { selected = i; render(); }
  function addToEnd(id) {
    plan.push({ id: id, m: byId[id].m });
    selected = plan.length - 1;
    render();
    timeline.scrollTo({ left: timeline.scrollWidth, behavior: "smooth" });
    var b = track.querySelector('.tl-block[data-index="' + selected + '"]');
    if (b) { b.classList.add("pop"); setTimeout(function () { b.classList.remove("pop"); }, 450); }
  }

  $("#insp-minus").addEventListener("click", function () { var p = plan[selected]; if (p.m > step(p)) { p.m -= step(p); render(); } });
  $("#insp-plus").addEventListener("click", function () { var p = plan[selected]; if (p.m < MAX_MIN) { p.m += step(p); render(); } });
  $("#b-rest").addEventListener("click", function () { addToEnd("rest"); });
  $("#insp-left").addEventListener("click", function () { move(selected, selected - 1); });
  $("#insp-right").addEventListener("click", function () { move(selected, selected + 1); });
  $("#insp-remove").addEventListener("click", function () { plan.splice(selected, 1); selected = -1; render(); });
  function move(from, to) {
    if (to < 0 || to >= plan.length) return;
    plan.splice(to, 0, plan.splice(from, 1)[0]);
    selected = to;
    render();
  }

  track.addEventListener("keydown", function (e) {
    var b = e.target.closest(".tl-block");
    if (!b) return;
    var i = +b.dataset.index;
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(i); }
    if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); plan.splice(i, 1); selected = -1; render(); }
    if (e.key === "ArrowLeft" && e.altKey) { e.preventDefault(); move(i, i - 1); }
    if (e.key === "ArrowRight" && e.altKey) { e.preventDefault(); move(i, i + 1); }
  });

  /* ---------- share and clear ---------- */
  $("#b-share").addEventListener("click", function () {
    save();
    var btn = this, url = location.href;
    var done = function () {
      btn.textContent = T("b_copied");
      setTimeout(function () { btn.textContent = T("b_copy"); }, 1800);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, fallback);
    else fallback();
    function fallback() {
      var ta = el("textarea"); ta.value = url; ta.setAttribute("readonly", "");
      ta.style.position = "fixed"; ta.style.opacity = "0"; document.body.appendChild(ta);
      ta.select(); try { document.execCommand("copy"); done(); } catch (e) {} ta.remove();
    }
  });
  $("#b-clear").addEventListener("click", function () { plan = []; selected = -1; render(); });

  /* ---------- library ---------- */
  var kind = "";
  function renderLibrary() {
    lib.innerHTML = "";
    LIB.forEach(function (it) {
      var c = el("div", "lib-card kind-" + it.k);
      c.dataset.id = it.id;
      c.dataset.k = it.k;
      c.dataset.search = fold([title(it), it.t, it.by, (it.mu || []).join(" ")].join(" "));
      var th = el("span", "lib-thumb" + (it.loc ? " photo" : ""));
      if (thumbSrc(it)) {
        var img = el("img"); img.src = thumbSrc(it); img.alt = ""; img.loading = "lazy";
        img.addEventListener("error", function () { img.remove(); });
        th.appendChild(img);
      } else if (it.k === "rest") th.appendChild(el("span", "lib-blank lib-rest", "⏸"));
      else th.appendChild(el("span", "lib-blank", it.t.slice(0, 1)));
      th.appendChild(el("span", "lib-min", minutesText(it.m)));
      c.appendChild(th);
      var body = el("span", "lib-body");
      var tt = el("span", "lib-title", title(it));
      if (it.k === "rest") tt.dataset.i18n = "b_rest";
      body.appendChild(tt);
      var meta = el("span", "lib-meta");
      var kd = el("span", "lib-kind"); kd.appendChild(el("i", "kind-dot"));
      kd.appendChild(el("span", null, T(KIND_KEY[it.k])));
      kd.lastChild.dataset.i18n = KIND_KEY[it.k];
      meta.appendChild(kd);
      body.appendChild(meta);
      c.appendChild(body);
      var add = el("button", "lib-add", "+");
      add.type = "button";
      add.setAttribute("aria-label", T("b_add") + ": " + title(it));
      add.addEventListener("click", function (e) { e.stopPropagation(); addToEnd(it.id); });
      c.appendChild(add);
      lib.appendChild(c);
    });
    filterLibrary();
  }
  function filterLibrary() {
    var words = fold(q.value.trim()).split(/\s+/).filter(Boolean);
    lib.querySelectorAll(".lib-card").forEach(function (c) {
      var ok = (!kind || c.dataset.k === kind) && words.every(function (w) { return c.dataset.search.indexOf(w) > -1; });
      c.hidden = !ok;
    });
  }
  q.addEventListener("input", filterLibrary);
  document.querySelectorAll(".lib-kinds .chip").forEach(function (chip) {
    chip.addEventListener("click", function () {
      kind = chip.dataset.kind;
      document.querySelectorAll(".lib-kinds .chip").forEach(function (x) { x.setAttribute("aria-pressed", String(x === chip)); });
      filterLibrary();
    });
  });

  /* ---------- drag and drop (mouse + touch) ---------- */
  var drag = null, marker = el("div", "tl-marker"), ghost = null;
  timeline.appendChild(marker);
  marker.hidden = true;

  function begin(e, src, id, index, x, y, isTouch) {
    drag = { src: src, id: id, index: index, x0: x, y0: y, touch: isTouch, active: false, timer: null };
    if (isTouch) drag.timer = setTimeout(function () { if (drag && !drag.active) start(x, y); }, 280);
  }
  function start(x, y) {
    drag.active = true;
    var it = byId[drag.id];
    ghost = el("div", "drag-ghost kind-" + it.k);
    ghost.appendChild(el("span", null, title(it)));
    document.body.appendChild(ghost);
    document.body.classList.add("is-dragging");
    if (drag.src === "tl") {
      var b = track.querySelector('.tl-block[data-index="' + drag.index + '"]');
      if (b) b.classList.add("lifted");
    }
    if (navigator.vibrate && drag.touch) { try { navigator.vibrate(12); } catch (e) {} }
    over(x, y);
  }
  function overTimeline(y) {
    var r = timeline.getBoundingClientRect();
    return y > r.top - 40 && y < r.bottom + 40;
  }
  function dropIndex(x) {
    var i = 0;
    track.querySelectorAll(".tl-block").forEach(function (b) {
      if (drag.src === "tl" && +b.dataset.index === drag.index) return;
      var r = b.getBoundingClientRect();
      if (x > r.left + r.width / 2) i++;
    });
    return i;
  }
  function over(x, y) {
    ghost.style.transform = "translate(" + (x + 12) + "px," + (y + 12) + "px)";
    var inside = overTimeline(y);
    timeline.classList.toggle("drop-ok", inside);
    ghost.classList.toggle("will-remove", !inside && drag.src === "tl");
    if (!inside) { marker.hidden = true; return; }
    // auto-scroll near the edges
    var r = timeline.getBoundingClientRect();
    if (x < r.left + 40) timeline.scrollLeft -= 14;
    if (x > r.right - 40) timeline.scrollLeft += 14;
    var idx = dropIndex(x), left = 0, n = 0;
    plan.forEach(function (p, i) {
      if (drag.src === "tl" && i === drag.index) return;
      if (n < idx) left += p.m * PPM;
      n++;
    });
    marker.hidden = false;
    marker.style.left = left + "px";
  }
  function finish(x, y) {
    if (drag.timer) clearTimeout(drag.timer);
    if (drag.active) {
      var inside = overTimeline(y);
      if (inside) {
        var idx = dropIndex(x);
        if (drag.src === "lib") plan.splice(idx, 0, { id: drag.id, m: byId[drag.id].m });
        else plan.splice(idx, 0, plan.splice(drag.index, 1)[0]);
        selected = idx;
      } else if (drag.src === "tl") {
        plan.splice(drag.index, 1);
        selected = -1;
      }
      cleanup();
      render();
    } else {
      var wasTl = drag.src === "tl", i = drag.index;
      cleanup();
      if (wasTl) select(i);
    }
  }
  function cleanup() {
    if (ghost) ghost.remove();
    ghost = null;
    marker.hidden = true;
    timeline.classList.remove("drop-ok");
    document.body.classList.remove("is-dragging");
    drag = null;
  }
  function sourceOf(target) {
    if (target.closest(".lib-add, button, a")) return null;
    var b = target.closest(".tl-block");
    if (b) return { src: "tl", id: plan[+b.dataset.index].id, index: +b.dataset.index };
    var c = target.closest(".lib-card");
    if (c) return { src: "lib", id: c.dataset.id, index: -1 };
    return null;
  }

  // mouse
  document.addEventListener("mousedown", function (e) {
    if (e.button !== 0) return;
    var s = sourceOf(e.target);
    if (!s) return;
    e.preventDefault();
    begin(e, s.src, s.id, s.index, e.clientX, e.clientY, false);
  });
  document.addEventListener("mousemove", function (e) {
    if (!drag || drag.touch) return;
    if (!drag.active) {
      if (Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 6) return;
      start(e.clientX, e.clientY);
    }
    over(e.clientX, e.clientY);
  });
  document.addEventListener("mouseup", function (e) { if (drag && !drag.touch) finish(e.clientX, e.clientY); });

  // touch: press and hold, then drag
  document.addEventListener("touchstart", function (e) {
    if (e.touches.length !== 1) return;
    var s = sourceOf(e.target);
    if (!s) return;
    var t = e.touches[0];
    begin(e, s.src, s.id, s.index, t.clientX, t.clientY, true);
  }, { passive: true });
  document.addEventListener("touchmove", function (e) {
    if (!drag || !drag.touch) return;
    var t = e.touches[0];
    if (!drag.active) {
      if (Math.hypot(t.clientX - drag.x0, t.clientY - drag.y0) > 10) { clearTimeout(drag.timer); drag = null; }
      return;
    }
    e.preventDefault();             // the page doesn't scroll while something is held
    drag.lastX = t.clientX; drag.lastY = t.clientY;
    over(t.clientX, t.clientY);
  }, { passive: false });
  document.addEventListener("touchend", function () {
    if (!drag || !drag.touch) return;
    finish(drag.lastX != null ? drag.lastX : drag.x0, drag.lastY != null ? drag.lastY : drag.y0);
  });
  document.addEventListener("touchcancel", function () { if (drag) { clearTimeout(drag.timer); cleanup(); } });
  // a long press shouldn't open the browser's menu on the cards
  document.addEventListener("contextmenu", function (e) { if (e.target.closest(".lib-card, .tl-block")) e.preventDefault(); });

  /* ---------- start, once the site script (translations) has run ---------- */
  function init() {
    load();
    renderLibrary();
    render();
  }
  if (document.readyState === "complete") init();
  else document.addEventListener("DOMContentLoaded", init);
  window.addEventListener("hashchange", function () { load(); render(); });
  window.addEventListener("resize", drawRuler);
  var wrap = document.querySelector(".timeline-wrap");
  window.addEventListener("scroll", function () { wrap.classList.toggle("stuck", wrap.getBoundingClientRect().top <= 0.5); }, { passive: true });
  document.addEventListener("mb:lang", function () {
    render();
    lib.querySelectorAll(".lib-add").forEach(function (b) {
      b.setAttribute("aria-label", T("b_add") + ": " + b.parentNode.querySelector(".lib-title").textContent);
    });
  });
})();
