/* Site words in three languages, filters on the home page, videos that play in place. */
(function () {
  "use strict";
  var STRINGS = {
    en: {
      focus_label: "Focus", focus_list: "Videos focused on it",
      j_map_hint: "Click another joint on the body to see what mobilises it.",
      joints_label: "Joints", joints_title: "Joints",
      mob_title: "Mobility", n_mob: "mobility drills", n_mob_one: "mobility drill",
      muscles_title: "Muscles", m_count: "{n} entries", m_count_one: "1 entry", m_map_hint: "Click another muscle on the body to see what works it.", m_intro: "Pick a muscle on the body, or in the list, to see every movement, stretch and workout that works it.", bm_front: "Front", bm_back: "Back",
      b_title: "Build a workout", b_intro: "Drag movements, stretches and videos onto the timeline. The page address keeps your workout, so you can share it.", b_total: "Total", b_copy: "Copy link", b_copied: "Link copied", b_clear: "Clear", b_timeline: "Timeline", b_empty: "Drop something here to start, or press + on any card below.", b_less: "1 step less", b_more: "1 step more", b_earlier: "Move earlier", b_later: "Move later", b_open: "Open", b_remove: "Remove", b_hint: "Drag blocks to reorder them, or drag one out of the timeline to remove it. On a phone: press and hold, then drag.", b_library: "Library", b_add: "Add to the workout", b_rest: "Rest", b_cta: "Build a workout", b_add_note: "Add to a workout",
      warmups: "Warm-up", warmup: "Warm-up", flows: "Flow", flow: "Flow", n_warmups: "warm-ups", n_warmups_one: "warm-up", n_flows: "flows", n_flows_one: "flow", n_sessions: "follow-along workouts", n_sessions_one: "follow-along workout", n_movements: "movements", n_movements_one: "movement", n_stretches: "stretches", n_stretches_one: "stretch", on_page: "On this page", movements: "Movements", stretches: "Stretching", stretch: "Stretch", notes: "Notes", movement: "Movement", session: "Follow-along workout", body_part: "Body part", level_label: "Level", level_1: "Beginner", level_2: "Intermediate", level_3: "Advanced", creator: "With", works: "Works", equipment: "Equipment", on_youtube: "Watch on YouTube", easier: "Easier", harder: "Harder", this_one: "This one", related: "Works the same muscles", progression: "Progression",
      skip: "Skip to content", footer: "Notes from the bar, the rings and the floor.", language: "Language",
      search_label: "Search notes and videos", search_ph: "Search {n} videos", categories: "Categories", all: "All",
      by_muscle: "By body part", follow: "Follow-along workouts", duration: "Duration",
      any_length: "Any length", len_short: "Up to 10 min", len_mid: "11–19 min", len_long: "20 min +",
      videos: "{n} videos", videos_one: "1 video", level: "Level {n}", play: "Play: {x}", more: "More in {x}",
      empty: "Nothing matches “{q}”. Try a move, like “squat”, or a channel.",
      nothing_yet: "Nothing written here yet.",
      nf_title: "This page isn’t in the notebook", nf_text: "The note may have been renamed.", nf_link: "See all notes"
    },
    fr: {
      focus_label: "Objectif", focus_list: "Vidéos centrées dessus",
      j_map_hint: "Clique sur une autre articulation pour voir ce qui la mobilise.",
      joints_label: "Articulations", joints_title: "Articulations",
      mob_title: "Mobilité", n_mob: "exercices de mobilité", n_mob_one: "exercice de mobilité",
      muscles_title: "Muscles", m_count: "{n} fiches", m_count_one: "1 fiche", m_map_hint: "Clique sur un autre muscle du corps pour voir ce qui le travaille.", m_intro: "Choisis un muscle sur le corps, ou dans la liste, pour voir tous les mouvements, étirements et séances qui le travaillent.", bm_front: "Face", bm_back: "Dos",
      b_title: "Composer une séance", b_intro: "Glisse des mouvements, des étirements et des vidéos sur la timeline. L’adresse de la page garde ta séance : il suffit de la partager.", b_total: "Total", b_copy: "Copier le lien", b_copied: "Lien copié", b_clear: "Tout effacer", b_timeline: "Timeline", b_empty: "Dépose un élément ici pour commencer, ou appuie sur + sur une carte en dessous.", b_less: "Un cran de moins", b_more: "Un cran de plus", b_earlier: "Avancer", b_later: "Reculer", b_open: "Ouvrir", b_remove: "Retirer", b_hint: "Glisse les blocs pour les réordonner, ou sors-en un de la timeline pour le retirer. Sur téléphone : appui long, puis glisse.", b_library: "Bibliothèque", b_add: "Ajouter à la séance", b_rest: "Repos", b_cta: "Composer une séance", b_add_note: "Ajouter à une séance",
      warmups: "Échauffement", warmup: "Échauffement", flows: "Flow", flow: "Flow", n_warmups: "échauffements", n_warmups_one: "échauffement", n_flows: "flows", n_flows_one: "flow", n_sessions: "séances à suivre", n_sessions_one: "séance à suivre", n_movements: "mouvements", n_movements_one: "mouvement", n_stretches: "étirements", n_stretches_one: "étirement", on_page: "Sur cette page", movements: "Mouvements", stretches: "Étirements", stretch: "Étirement", notes: "Notes", movement: "Mouvement", session: "Séance à suivre", body_part: "Partie du corps", level_label: "Niveau", level_1: "Débutant", level_2: "Intermédiaire", level_3: "Avancé", creator: "Avec", works: "Travaille", equipment: "Matériel", on_youtube: "Voir sur YouTube", easier: "Plus facile", harder: "Plus dur", this_one: "Celui-ci", related: "Travaille les mêmes muscles", progression: "Progression",
      skip: "Aller au contenu", footer: "Notes de barre, d’anneaux et de sol.", language: "Langue",
      search_label: "Chercher dans les notes et les vidéos", search_ph: "Chercher parmi {n} vidéos", categories: "Catégories", all: "Tout",
      by_muscle: "Par partie du corps", follow: "Séances à suivre", duration: "Durée",
      any_length: "Toutes durées", len_short: "Jusqu’à 10 min", len_mid: "11–19 min", len_long: "20 min et +",
      videos: "{n} vidéos", videos_one: "1 vidéo", level: "Niveau {n}", play: "Lire : {x}", more: "Aussi dans {x}",
      empty: "Rien ne correspond à « {q} ». Essayez un mouvement, comme « squat », ou une chaîne.",
      nothing_yet: "Rien d’écrit ici pour l’instant.",
      nf_title: "Cette page n’est pas dans le carnet", nf_text: "La note a peut-être été renommée.", nf_link: "Voir toutes les notes"
    },
    it: {
      focus_label: "Obiettivo", focus_list: "Video dedicati",
      j_map_hint: "Clicca un’altra articolazione per vedere cosa la mobilizza.",
      joints_label: "Articolazioni", joints_title: "Articolazioni",
      mob_title: "Mobilità", n_mob: "esercizi di mobilità", n_mob_one: "esercizio di mobilità",
      muscles_title: "Muscoli", m_count: "{n} schede", m_count_one: "1 scheda", m_map_hint: "Clicca un altro muscolo sul corpo per vedere cosa lo allena.", m_intro: "Scegli un muscolo sul corpo, o nella lista, per vedere tutti i movimenti, gli allungamenti e gli allenamenti che lo lavorano.", bm_front: "Davanti", bm_back: "Dietro",
      b_title: "Componi un allenamento", b_intro: "Trascina movimenti, allungamenti e video sulla timeline. L’indirizzo della pagina conserva l’allenamento, così puoi condividerlo.", b_total: "Totale", b_copy: "Copia il link", b_copied: "Link copiato", b_clear: "Svuota", b_timeline: "Timeline", b_empty: "Trascina qui un elemento per iniziare, o premi + su una scheda qui sotto.", b_less: "Un passo in meno", b_more: "Un passo in più", b_earlier: "Sposta prima", b_later: "Sposta dopo", b_open: "Apri", b_remove: "Togli", b_hint: "Trascina i blocchi per riordinarli, o portane uno fuori dalla timeline per toglierlo. Sul telefono: tieni premuto, poi trascina.", b_library: "Libreria", b_add: "Aggiungi all’allenamento", b_rest: "Pausa", b_cta: "Componi un allenamento", b_add_note: "Aggiungi a un allenamento",
      warmups: "Riscaldamento", warmup: "Riscaldamento", flows: "Flow", flow: "Flow", n_warmups: "riscaldamenti", n_warmups_one: "riscaldamento", n_flows: "flow", n_flows_one: "flow", n_sessions: "allenamenti da seguire", n_sessions_one: "allenamento da seguire", n_movements: "movimenti", n_movements_one: "movimento", n_stretches: "allungamenti", n_stretches_one: "allungamento", on_page: "In questa pagina", movements: "Movimenti", stretches: "Allungamento", stretch: "Allungamento", notes: "Note", movement: "Movimento", session: "Allenamento da seguire", body_part: "Parte del corpo", level_label: "Livello", level_1: "Principiante", level_2: "Intermedio", level_3: "Avanzato", creator: "Con", works: "Lavora", equipment: "Attrezzi", on_youtube: "Guarda su YouTube", easier: "Più facile", harder: "Più difficile", this_one: "Questo", related: "Lavora gli stessi muscoli", progression: "Progressione",
      skip: "Vai al contenuto", footer: "Appunti di sbarra, anelli e pavimento.", language: "Lingua",
      search_label: "Cerca tra note e video", search_ph: "Cerca tra {n} video", categories: "Categorie", all: "Tutto",
      by_muscle: "Per parte del corpo", follow: "Allenamenti da seguire", duration: "Durata",
      any_length: "Qualsiasi durata", len_short: "Fino a 10 min", len_mid: "11–19 min", len_long: "20 min e oltre",
      videos: "{n} video", videos_one: "1 video", level: "Livello {n}", play: "Riproduci: {x}", more: "Altro in {x}",
      empty: "Niente corrisponde a «{q}». Prova un movimento, come «squat», o un canale.",
      nothing_yet: "Ancora niente qui.",
      nf_title: "Questa pagina non è nel quaderno", nf_text: "Forse la nota è stata rinominata.", nf_link: "Vedi tutte le note"
    },
    de: {
      focus_label: "Schwerpunkt", focus_list: "Videos dazu",
      j_map_hint: "Klick auf ein anderes Gelenk, um zu sehen, was es mobilisiert.",
      joints_label: "Gelenke", joints_title: "Gelenke",
      mob_title: "Mobilität", n_mob: "Mobilitätsübungen", n_mob_one: "Mobilitätsübung",
      muscles_title: "Muskeln", m_count: "{n} Einträge", m_count_one: "1 Eintrag", m_map_hint: "Klick auf einen anderen Muskel am Körper, um zu sehen, was ihn trainiert.", m_intro: "Wähl einen Muskel am Körper oder in der Liste, um alle Übungen, Dehnungen und Workouts zu sehen, die ihn trainieren.", bm_front: "Vorne", bm_back: "Hinten",
      b_title: "Workout zusammenstellen", b_intro: "Zieh Übungen, Dehnungen und Videos auf die Timeline. Die Adresse der Seite speichert dein Workout, so kannst du es teilen.", b_total: "Gesamt", b_copy: "Link kopieren", b_copied: "Link kopiert", b_clear: "Leeren", b_timeline: "Timeline", b_empty: "Leg hier etwas ab, um anzufangen, oder tippe unten auf + bei einer Karte.", b_less: "Einen Schritt weniger", b_more: "Einen Schritt mehr", b_earlier: "Nach vorne", b_later: "Nach hinten", b_open: "Öffnen", b_remove: "Entfernen", b_hint: "Zieh Blöcke, um sie umzusortieren, oder zieh einen aus der Timeline, um ihn zu entfernen. Am Handy: gedrückt halten, dann ziehen.", b_library: "Bibliothek", b_add: "Zum Workout hinzufügen", b_rest: "Pause", b_cta: "Workout zusammenstellen", b_add_note: "Zu einem Workout hinzufügen",
      warmups: "Aufwärmen", warmup: "Aufwärmen", flows: "Flow", flow: "Flow", n_warmups: "Aufwärmprogramme", n_warmups_one: "Aufwärmprogramm", n_flows: "Flows", n_flows_one: "Flow", n_sessions: "Workouts zum Mitmachen", n_sessions_one: "Workout zum Mitmachen", n_movements: "Übungen", n_movements_one: "Übung", n_stretches: "Dehnübungen", n_stretches_one: "Dehnübung", on_page: "Auf dieser Seite", movements: "Übungen", stretches: "Dehnen", stretch: "Dehnübung", notes: "Notizen", movement: "Übung", session: "Workout zum Mitmachen", body_part: "Körperpartie", level_label: "Niveau", level_1: "Anfänger", level_2: "Fortgeschritten", level_3: "Profi", creator: "Mit", works: "Trainiert", equipment: "Ausrüstung", on_youtube: "Auf YouTube ansehen", easier: "Leichter", harder: "Schwerer", this_one: "Diese", related: "Trainiert dieselben Muskeln", progression: "Progression",
      skip: "Zum Inhalt springen", footer: "Notizen von der Stange, den Ringen und dem Boden.", language: "Sprache",
      search_label: "Notizen und Videos durchsuchen", search_ph: "{n} Videos durchsuchen", categories: "Kategorien", all: "Alle",
      by_muscle: "Nach Körperpartie", follow: "Workouts zum Mitmachen", duration: "Dauer",
      any_length: "Jede Länge", len_short: "Bis 10 Min.", len_mid: "11–19 Min.", len_long: "20 Min. +",
      videos: "{n} Videos", videos_one: "1 Video", level: "Niveau {n}", play: "Abspielen: {x}", more: "Mehr in {x}",
      empty: "Nichts passt zu „{q}“. Versuch eine Übung wie „Squat“ oder einen Kanal.",
      nothing_yet: "Hier steht noch nichts.",
      nf_title: "Diese Seite ist nicht im Notizbuch", nf_text: "Die Notiz wurde vielleicht umbenannt.", nf_link: "Alle Notizen ansehen"
    }
  };

  var page = {};
  try { page = JSON.parse(document.getElementById("page-i18n").textContent); } catch (e) {}
  var langs = page.languages || ["en"];
  var root = document.documentElement;
  var lang = root.lang || langs[0];

  function t(key, el) {
    var s = (STRINGS[lang] || STRINGS.en);
    var n = el && el.getAttribute("data-n");
    if (n === "1" && (s[key + "_one"] || STRINGS.en[key + "_one"])) key = key + "_one";
    var str = s[key] || STRINGS.en[key] || "";
    var x = el && el.getAttribute("data-x");
    var lx = el && el.getAttribute("data-label-x");
    if (lx && page.labels && page.labels[lx]) x = page.labels[lx][lang] || x;
    return str.replace("{n}", n || "").replace("{x}", x || "");
  }

  function apply() {
    root.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      var key = el.getAttribute("data-i18n");
      if (key === "tagline" && page.tagline) { el.textContent = page.tagline[lang] || el.textContent; return; }
      var s = t(key, el);
      if (s) el.textContent = s;
    });
    document.querySelectorAll("[data-i18n-attr]").forEach(function (el) {
      var spec = el.getAttribute("data-i18n-attr").split(":");
      var s = t(spec[1], el);
      if (s) el.setAttribute(spec[0], s);
    });
    document.querySelectorAll("[data-label]").forEach(function (el) {
      var names = page.labels && page.labels[el.getAttribute("data-label")];
      if (names && names[lang]) el.textContent = names[lang];
    });
    document.querySelectorAll(".lang-switch button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-lang") === lang));
    });
    root.classList.remove("i18n-pending");
  }

  window.mbT = function (key) { var d = STRINGS[lang] || STRINGS.en; return d[key] || STRINGS.en[key] || key; };

  document.addEventListener("click", function (e) {
    var b = e.target.closest(".lang-switch button");
    if (!b) return;
    lang = b.getAttribute("data-lang");
    try { localStorage.setItem("lang", lang); } catch (err) {}
    apply();
    try { document.dispatchEvent(new CustomEvent("mb:lang")); } catch (err) {}
    filter();
  });

  /* ---------- Videos play in place (no YouTube cookies until you press play) ---------- */
  document.addEventListener("click", function (e) {
    var b = e.target.closest(".video-play");
    if (!b) return;
    var fig = b.closest(".video");
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + fig.getAttribute("data-vid") +
      "?autoplay=1&rel=0&start=" + (fig.getAttribute("data-start") || 0);
    f.title = b.getAttribute("aria-label") || "YouTube";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    b.replaceWith(f);
  });

  /* ---------- Home page filters ---------- */
  var q = document.getElementById("q");
  var muscle = "", len = "";
  var fold = function (s) { return s.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); };

  function filter() {
    if (!q) return;
    var words = fold(q.value.trim()).split(/\s+/).filter(Boolean);
    var ok = function (el) {
      var hay = el.getAttribute("data-search") || "";
      var mus = " " + (el.getAttribute("data-muscles") || "") + " ";
      return (!muscle || mus.indexOf(" " + muscle + " ") > -1) &&
        words.every(function (w) { return hay.indexOf(w) > -1; });
    };
    var total = 0;
    document.querySelectorAll(".filterable").forEach(function (sec) {
      var n = 0;
      sec.querySelectorAll(".card").forEach(function (c) { var y = ok(c); c.hidden = !y; if (y) n++; });
      sec.hidden = n === 0; total += n;
    });
    var range = len ? len.split("-").map(Number) : null;
    var follow = document.querySelector(".follow");
    if (follow) {
      var n = 0;
      follow.querySelectorAll(".video").forEach(function (v) {
        var m = Number(v.getAttribute("data-min") || -1);
        var y = ok(v) && (!range || (m >= range[0] && m <= range[1]));
        v.hidden = !y; if (y) n++;
      });
      follow.hidden = n === 0 && !range; total += n;
    }
    updateOutline();
    var empty = document.querySelector(".empty");
    if (empty) {
      empty.hidden = total > 0;
      empty.textContent = (STRINGS[lang] || STRINGS.en).empty.replace("{q}", q.value.trim());
    }
  }

  document.addEventListener("click", function (e) {
    var tab = e.target.closest(".tab"), chip = e.target.closest(".chip[data-len]");
    if (tab) {
      pickMuscle(tab.getAttribute("data-muscle"));
      try {   /* keep the choice in the address, so back/share keep it */
        var url = new URL(location.href);
        if (muscle) url.searchParams.set("muscle", muscle); else url.searchParams.delete("muscle");
        history.replaceState(null, "", url.pathname + url.search + url.hash);
      } catch (err) {}
    }
    if (chip) {
      len = chip.getAttribute("data-len");
      document.querySelectorAll(".chip[data-len]").forEach(function (x) { x.setAttribute("aria-pressed", String(x === chip)); });
      filter();
    }
  });
  if (q) q.addEventListener("input", filter);

  function pickMuscle(m) {
    var tab = document.querySelector('.tab[data-muscle="' + (m || "").replace(/"/g, "") + '"]');
    if (!tab) return;
    muscle = m || "";
    document.querySelectorAll(".tab").forEach(function (x) { x.setAttribute("aria-pressed", String(x === tab)); });
    filter();
  }

  /* ---------- outline on the left: mark the section being read ---------- */
  var outline = document.querySelector(".outline");
  function updateOutline() {
    if (!outline) return;
    var links = outline.querySelectorAll("a[data-target]"), current = null;
    links.forEach(function (a) {
      var h = document.getElementById(a.getAttribute("data-target"));
      var sec = h && h.closest("section");
      var gone = !sec || sec.hidden;
      a.parentNode.hidden = gone;
      if (!gone && h.getBoundingClientRect().top < window.innerHeight * 0.4) current = a;
    });
    if (!current) current = Array.prototype.find.call(links, function (a) { return !a.parentNode.hidden; });
    links.forEach(function (a) { a.classList.toggle("active", a === current); });
  }
  var ticking = false;
  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () { ticking = false; updateOutline(); });
  }, { passive: true });
  window.addEventListener("resize", updateOutline);

  /* arriving from a muscle tag on a note page: ?muscle=abs */
  try {
    var wanted = new URLSearchParams(location.search).get("muscle");
    if (wanted) pickMuscle(wanted);
  } catch (err) {}

  /* hide the broken-image icon if a thumbnail can't load */
  document.querySelectorAll(".video-play img, .card-thumbs img").forEach(function (img) {
    var gone = function () { img.classList.add("gone"); };
    if (img.complete && !img.naturalWidth) gone(); else img.addEventListener("error", gone);
  });

  apply();
  updateOutline();

  // move pages: a muscle or joint chip lights its part of the body map
  document.querySelectorAll(".mchip[data-regions], .mchip[data-joints]").forEach(function (c) {
    var sel = c.dataset.joints
      ? ['.anatomy-map [data-joint="' + c.dataset.joints + '"]']
      : (c.dataset.regions || "").split(" ").filter(Boolean).map(function (r) { return '.anatomy-map [data-region="' + r + '"]'; });
    if (!sel.length) return;
    var on = function (v) { document.querySelectorAll(sel.join(",")).forEach(function (p) { p.classList.toggle("hl", v); }); };
    ["mouseenter", "focus"].forEach(function (e) { c.addEventListener(e, function () { on(true); }); });
    ["mouseleave", "blur"].forEach(function (e) { c.addEventListener(e, function () { on(false); }); });
  });
})();
