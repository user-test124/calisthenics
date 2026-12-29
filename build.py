#!/usr/bin/env python3
"""Build the calisthenics site from a folder of Obsidian markdown notes.

Two kinds of notes (see the templates in the vault), told apart by `type:`:

  type: movement                 type: session
  muscles: [core, abs]           video: https://youtube.com/watch?v=...
  level: 2                       creator: Chris Heria
  equipment: [rings]             duration: 10
  easier: "[[Plank]]"            muscles: [core]
  harder: "[[Dragon Flag]]"      level: 2
                                 equipment: [none]

`type: stretching` and `type: mobility` take the same properties and body as a
movement and each get their own section on the home page.

A movement's body holds a short description, a `## Videos` list and
`## Key points`. A session's body is free text about the workout.

Notes without `type:` are shown as they are written: headings become sections,
"Difficulty N" headings show as levels, list items with a YouTube link become
video cards, and "Follow-along" sections feed the home page's workout list.

Keeping notes off the public site: `publish: false` or `draft: true` in a note,
or a file or folder whose name starts with "_" (e.g. _private/, _idea.md).
The vault's own sync (learn/.github/scripts/export_notes.py) applies these rules
before anything reaches content/; this build applies them again, so a preview of
the raw vault shows what the published site will show.

Usage:
    python build.py                                  # reads ./content, writes ./_site
    python build.py --content path/to/notes --serve
"""
from __future__ import annotations

import re
import shutil
import sys
import unicodedata
from pathlib import Path

# --------------------------------------------------------------------------
# Settings — change freely
# --------------------------------------------------------------------------
SITE_TITLE = "Move Blocks"
LANGUAGES = ["en", "fr", "it", "de"]          # site words only; the notes stay as written
SITE_TAGLINE = {
    "en": "Movements, progressions and follow-along workouts worth coming back to.",
    "fr": "Mouvements, progressions et séances à suivre, à garder sous la main.",
    "it": "Movimenti, progressioni e allenamenti da seguire, da tenere a portata di mano.",
    "de": "Übungen, Progressionen und Workouts zum Mitmachen, die man immer wieder braucht.",
}
SITE_URL = "https://user-test124.github.io/calisthenics"

# Names of muscles, equipment and folders in each language. Anything missing
# shows under its own name ("parallettes" -> "Parallettes").
LABELS: dict[str, dict[str, str]] = {
    "back":       {"en": "Back",       "fr": "Dos",          "it": "Schiena", "de": "Rücken"},
    "chest":      {"en": "Chest",      "fr": "Pectoraux",    "it": "Petto", "de": "Brust"},
    "shoulders":  {"en": "Shoulders",  "fr": "Épaules",      "it": "Spalle", "de": "Schultern"},
    "arms":       {"en": "Arms",       "fr": "Bras",         "it": "Braccia", "de": "Arme"},
    "core":       {"en": "Core",       "fr": "Gainage",      "it": "Core", "de": "Rumpf"},
    "abs":        {"en": "Abs",        "fr": "Abdos",        "it": "Addominali", "de": "Bauch"},
    "obliques":   {"en": "Obliques",   "fr": "Obliques",     "it": "Obliqui", "de": "Schräge Bauchmuskeln"},
    "legs":       {"en": "Legs",       "fr": "Jambes",       "it": "Gambe", "de": "Beine"},
    "quads":      {"en": "Quads",      "fr": "Quadriceps",   "it": "Quadricipiti", "de": "Quadrizeps"},
    "hamstrings": {"en": "Hamstrings", "fr": "Ischios",      "it": "Femorali", "de": "Beinbeuger"},
    "glutes":     {"en": "Glutes",     "fr": "Fessiers",     "it": "Glutei", "de": "Gesäß"},
    "adductors":  {"en": "Adductors",  "fr": "Adducteurs",   "it": "Adduttori", "de": "Adduktoren"},
    "neck":       {"en": "Neck",       "fr": "Cou",          "it": "Collo", "de": "Nacken"},
    "hip flexor": {"en": "Hip flexors", "fr": "Fléchisseurs de hanche", "it": "Flessori dell'anca", "de": "Hüftbeuger"},
    "hip-flexors": {"en": "Hip flexors", "fr": "Fléchisseurs de hanche", "it": "Flessori dell'anca", "de": "Hüftbeuger"},
    "mobility":   {"en": "Mobility",   "fr": "Mobilité",     "it": "Mobilità", "de": "Mobilität"},
    "posture":    {"en": "Posture",    "fr": "Posture",      "it": "Postura", "de": "Haltung"},
    "full-body":  {"en": "Full body",  "fr": "Corps entier", "it": "Total body", "de": "Ganzkörper"},
    "skills":     {"en": "Skills",     "fr": "Figures",      "it": "Skill", "de": "Skills"},
    "none":       {"en": "No equipment", "fr": "Sans matériel", "it": "Senza attrezzi", "de": "Ohne Geräte"},
    "bar":        {"en": "Bar",        "fr": "Barre",        "it": "Sbarra", "de": "Stange"},
    "rings":      {"en": "Rings",      "fr": "Anneaux",      "it": "Anelli", "de": "Ringe"},
    "parallettes": {"en": "Parallettes", "fr": "Parallettes", "it": "Parallette", "de": "Parallettes"},
    "chair":      {"en": "Chair",      "fr": "Chaise",       "it": "Sedia", "de": "Stuhl"},
    "wall":       {"en": "Wall",       "fr": "Mur",          "it": "Muro", "de": "Wand"},
    "towel":      {"en": "Towel",      "fr": "Serviette",    "it": "Asciugamano", "de": "Handtuch"},
    "band":       {"en": "Band",       "fr": "Élastique",    "it": "Elastico", "de": "Fitnessband"},
    "elastic band": {"en": "Elastic band", "fr": "Élastique", "it": "Elastico", "de": "Fitnessband"},
    "barbell":    {"en": "Barbell",    "fr": "Barre de musculation", "it": "Bilanciere", "de": "Langhantel"},
    "door":       {"en": "Door frame", "fr": "Cadre de porte", "it": "Telaio della porta", "de": "Türrahmen"},
    "deltoid":    {"en": "Deltoids",   "fr": "Deltoïdes",    "it": "Deltoidi",     "de": "Deltamuskel"},
    "trapezoid":  {"en": "Trapezius",  "fr": "Trapèzes",     "it": "Trapezio",     "de": "Trapezmuskel"},
    "trapezius":  {"en": "Trapezius",  "fr": "Trapèzes",     "it": "Trapezio",     "de": "Trapezmuskel"},
    "ankle":      {"en": "Ankle",      "fr": "Cheville",     "it": "Caviglia",     "de": "Sprunggelenk"},
    "knee":       {"en": "Knee",       "fr": "Genou",        "it": "Ginocchio",    "de": "Knie"},
    "hip":        {"en": "Hip",        "fr": "Hanche",       "it": "Anca",         "de": "Hüfte"},
    "spine":      {"en": "Spine",      "fr": "Colonne",      "it": "Colonna",      "de": "Wirbelsäule"},
    "shoulder":   {"en": "Shoulder",   "fr": "Épaule",       "it": "Spalla",       "de": "Schulter"},
    "elbow":      {"en": "Elbow",      "fr": "Coude",        "it": "Gomito",       "de": "Ellbogen"},
    "wrist":      {"en": "Wrist",      "fr": "Poignet",      "it": "Polso",        "de": "Handgelenk"},
    "wrists":     {"en": "Wrists",     "fr": "Poignets",     "it": "Polsi",        "de": "Handgelenke"},
    "foam-roller": {"en": "Foam roller", "fr": "Rouleau de massage", "it": "Rullo", "de": "Faszienrolle"},
    "_":          {"en": "General",    "fr": "Général",      "it": "Generale", "de": "Allgemein"},
}

IGNORED_DIRS = {"ressource", "resources", "attachments", "assets", "templates", ".obsidian"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".svg"}
VIDEO_EXT = {".mp4", ".webm", ".mov"}

FOLLOW_ALONG = re.compile(r"follow[\s-]*along|à suivre|routine", re.I)
LEVEL = re.compile(r"^(?:difficulty|difficulté|difficulte|level|niveau|livello)\s*(\d+)\s*$", re.I)
DURATION = re.compile(r"^(\d+)\s*(?:min|mins|minutes|minute|mn|')$", re.I)
URL = re.compile(r"https?://[^\s<>\)\]]+")
MD_LINK = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")
EMBED = re.compile(r"!\[\[([^\]|#]+)(?:[|#][^\]]*)?\]\]")
MD_EMBED = re.compile(r"!\[[^\]]*\]\((?!https?://)([^)]+)\)")
WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]+))?\]\]")
FRONT = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n?", re.S)
SKIP_LINK_WORDS = {"source", "link", "lien", "video", "vidéo", ""}

HERE = Path(__file__).resolve().parent
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{2,39}")


# --------------------------------------------------------------------------
# What stays private
# --------------------------------------------------------------------------
# Same rules as the vault's shared export (learn/.github/scripts/export_notes.py),
# so a local preview of the raw vault shows what the published site will show.
def is_private(text: str) -> bool:
    m = FRONT.match(text.lstrip("\ufeff"))
    return bool(m and re.search(r"^(?:publish:\s*['\"]?(?:false|no|off|0)|draft:\s*['\"]?(?:true|yes|on|1))['\"]?\s*$",
                                m.group(1), re.M | re.I))


def hidden_path(rel: Path) -> bool:
    return any(p.startswith(("_", ".")) for p in rel.parts)


def nfc_lower(name: str) -> str:
    return unicodedata.normalize("NFC", name).lower()


def unquote_path(s: str) -> str:
    from urllib.parse import unquote
    return unquote(s.split()[0] if s.strip() else s)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower() or "note"


def fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c)).lower()


def label(key: str, lang: str | None = None) -> str:
    key = (key or "_").lower()
    own = key.replace("_", " ").replace("-", " ").strip()
    own = own[:1].upper() + own[1:]
    return (LABELS.get(key) or {}).get(lang or LANGUAGES[0]) or own


def as_list(v) -> list[str]:
    if v is None or v == "":
        return []
    if isinstance(v, (list, tuple)):
        return [str(x).strip().lower() for x in v if str(x).strip()]
    return [s.strip().lower() for s in str(v).split(",") if s.strip()]


def as_int(v) -> int | None:
    m = re.search(r"\d+", str(v or ""))
    return int(m.group()) if m else None


def youtube(url: str) -> tuple[str, int] | None:
    """(video id, start second) for any YouTube-ish link, Google video results included."""
    from urllib.parse import parse_qs, unquote, urlparse
    try:
        u = urlparse(url)
    except ValueError:
        return None
    host = u.netloc.lower().removeprefix("www.").removeprefix("m.")
    q = parse_qs(u.query)
    vid = ""
    if host == "youtu.be":
        vid = u.path.strip("/").split("/")[0]
    elif host.endswith("youtube.com") or host.endswith("youtube-nocookie.com"):
        if "v" in q:
            vid = q["v"][0]
        else:
            m = re.match(r"/(?:embed|shorts|live|v)/([\w-]{11})", u.path)
            vid = m.group(1) if m else ""
    elif host.startswith("google.") and "vid:" in url:
        m = re.search(r"vid:([\w-]{11})", unquote(url))
        vid = m.group(1) if m else ""
    if not re.fullmatch(r"[\w-]{11}", vid or ""):
        return None
    start = 0
    t = (q.get("t") or q.get("start") or [""])[0]
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s?)?", t)
    if t and m:
        h, mi, s = (int(x) if x else 0 for x in m.groups())
        start = h * 3600 + mi * 60 + s
    return vid, start


def channel(url: str) -> str:
    from urllib.parse import parse_qs, unquote, urlparse
    name = (parse_qs(urlparse(url).query).get("ab_channel") or [""])[0]
    return unquote(name).replace("™", "").strip()


def domain(url: str) -> str:
    from urllib.parse import urlparse
    return urlparse(url).netloc.lower().removeprefix("www.")


# --------------------------------------------------------------------------
# Site build (needs the packages in requirements.txt)
# --------------------------------------------------------------------------
def build_site(content: Path, out: Path):
    import hashlib
    import html
    import json
    from dataclasses import dataclass, field

    import yaml
    from jinja2 import Environment, FileSystemLoader, select_autoescape
    from markdown_it import MarkdownIt

    md = MarkdownIt("commonmark", {"typographer": True})
    warnings: list[str] = []

    @dataclass
    class Item:
        kind: str                 # video | link | image | text
        title: str = ""
        url: str = ""
        vid: str = ""
        start: int = 0
        minutes: int | None = None
        channel: str = ""
        html: str = ""
        para: bool = False        # text written as a paragraph, not a bullet
        follow: bool = False
        note: object = None

        @property
        def thumb(self) -> str:
            return f"https://i.ytimg.com/vi/{self.vid}/mqdefault.jpg"

        @property
        def search(self) -> str:
            n = self.note
            return fold(" ".join([self.title, self.channel] + ([n.title] + n.muscles if n else [])))

        @property
        def muscles(self) -> str:
            return " ".join(self.note.muscles) if self.note else ""

    @dataclass
    class Group:
        title: str
        items: list = field(default_factory=list)

    @dataclass
    class Section:
        title: str
        level: int | None = None
        follow: bool = False
        groups: list = field(default_factory=list)

    @dataclass
    class Note:
        path: Path
        rel: str
        title: str
        kind: str                         # movement | mobility | stretching | session | warm-up | flow | muscle | note
        props: dict
        slug: str = ""
        sections: list = field(default_factory=list)
        main: Item | None = None          # a session's video

        @property
        def muscles(self) -> list[str]:
            m = as_list(self.props.get("muscles"))
            if not m and self.kind == "note":
                folder = self.rel.split("/")[0].lower() if "/" in self.rel else ""
                m = [folder] if folder else []
                if self.path.stem.lower() in LABELS and self.path.stem.lower() not in m:
                    m.append(self.path.stem.lower())   # old notes named after a muscle: "Chest", "core"
            return m

        @property
        def equipment(self) -> list[str]:
            return as_list(self.props.get("equipment"))

        @property
        def joints(self) -> list[str]:
            return as_list(self.props.get("joints"))

        @property
        def level(self) -> int | None:
            return as_int(self.props.get("level"))

        @property
        def items(self) -> list:
            return [i for s in self.sections for g in s.groups for i in g.items]

        @property
        def images(self) -> list:
            return [i for i in self.items if i.kind == "image"]

        @property
        def clips(self) -> list:
            return [i for i in self.items if i.kind == "clip"]

        @property
        def videos(self) -> list:
            return ([self.main] if self.main else []) + [i for i in self.items if i.kind == "video"]

        @property
        def levels(self) -> list[int]:
            if self.level:
                return [self.level]
            return sorted({s.level for s in self.sections if s.level})

        @property
        def search(self) -> str:
            words = [self.title] + self.muscles + [label(m) for m in self.muscles] + self.equipment
            words += [s.title for s in self.sections] + [g.title for s in self.sections for g in s.groups]
            words += [i.title + " " + i.channel for i in self.items]
            return fold(" ".join(words))

    # ---- files and media -------------------------------------------------
    files: dict[str, Path] = {}
    for p in sorted(content.rglob("*")):
        if p.is_file() and not hidden_path(p.relative_to(content)):
            files.setdefault(nfc_lower(p.name), p)
    media: dict[Path, str] = {}

    def media_url(name: str):
        name = re.sub(r'\s+"[^"]*"\s*$', "", name.strip()).strip("<>")
        p = files.get(nfc_lower(Path(name).name))
        if not p:
            return None
        if p not in media:
            digest = hashlib.sha1(str(p.relative_to(content)).encode()).hexdigest()[:8]
            media[p] = f"media/{digest}-{slugify(p.stem)}{p.suffix.lower()}"
        return media[p], p.suffix.lower()

    def inline_html(text: str, where: Path) -> str:
        stash: list[str] = []

        def hold(m):
            found = media_url(unquote_path(m.group(1)))
            if not found:
                warnings.append(f"{where.name}: can't find {m.group(1)}")
                stash.append("")
            else:
                src, ext = found
                tag = (f'<video controls preload="metadata" src="@@root@@{html.escape(src)}"></video>' if ext in VIDEO_EXT
                       else f'<img src="@@root@@{html.escape(src)}" alt="" loading="lazy">')
                stash.append(tag)
            return f"@@S{len(stash) - 1}@@"

        text = EMBED.sub(hold, text)
        text = MD_EMBED.sub(hold, text)
        def link(m):
            shown = html.escape((m.group(2) or m.group(1)).strip())
            stash.append(f'<a href="@@note:{html.escape(m.group(1).strip())}@@">{shown}</a>')
            return f"@@S{len(stash) - 1}@@"

        text = WIKILINK.sub(link, text)
        out = md.renderInline(text)
        return re.sub(r"@@S(\d+)@@", lambda m: stash[int(m.group(1))], out)

    def parse_item(raw: str, where: Path, follow: bool, para: bool = False) -> Item | None:
        text = raw.strip()
        if not re.sub(r"[\s\-–—•*​]+", "", text):
            return None
        bare = MD_LINK.sub(lambda m: "" if m.group(1).strip().lower() in SKIP_LINK_WORDS else m.group(1), text)
        urls = [u for _, u in MD_LINK.findall(text)] + URL.findall(bare)
        bare = URL.sub("", bare)
        alone = EMBED.fullmatch(text) or MD_EMBED.fullmatch(text)
        if alone:
            found = media_url(unquote_path(alone.group(1)))
            if found and found[1] in IMAGE_EXT:
                return Item(kind="image", url=found[0], follow=follow)
            if found and found[1] in VIDEO_EXT:      # a short clip: plays on a loop, like an animation
                return Item(kind="clip", url=found[0], follow=follow)
        if not urls or EMBED.search(text) or (para and len(bare.split()) > 12):
            return Item(kind="text", html=inline_html(text, where), para=para, follow=follow)
        url = urls[0].rstrip(".,;")
        parts = [p.strip(" :–—-*_") for p in re.split(r"\s+[-–—]\s+|\s*:\s*$|^\s*[-–—]\s*|\s+[-–—]\s*$", bare)]
        minutes, keep = None, []
        for p in filter(None, parts):
            m = DURATION.match(p)
            if m and minutes is None:
                minutes = int(m.group(1))
            else:
                keep.append(p)
        title = " · ".join(keep)
        yt = youtube(url)
        if yt:
            return Item(kind="video", title=title, url=url, vid=yt[0], start=yt[1], minutes=minutes,
                        channel=channel(url), follow=follow)
        return Item(kind="link", title=title or domain(url), url=url, minutes=minutes, channel=domain(url), follow=follow)

    def read_note(path: Path) -> Note:
        rel = path.relative_to(content).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        props: dict = {}
        m = FRONT.match(text)
        if m:
            try:
                props = yaml.safe_load(m.group(1)) or {}
            except yaml.YAMLError as e:
                warnings.append(f"{rel}: properties can't be read ({e.__class__.__name__})")
            props = props if isinstance(props, dict) else {}
            text = text[m.end():]
        props = {str(k).lower(): v for k, v in props.items()}
        kind = str(props.get("type") or "").strip().lower()
        kind = kind if kind in {"movement", "mobility", "stretching", "session", "warm-up", "flow", "muscle"} else "note"

        title = str(props.get("title") or path.stem)
        lines = text.split("\n")
        first = next((i for i, l in enumerate(lines) if l.strip()), None)
        if first is not None and re.match(r"^#\s+\S", lines[first]):
            title = lines[first][2:].strip()
            lines = lines[first + 1:]

        note = Note(path=path, rel=rel, title=title, kind=kind, props=props)
        section = Section(title="")
        group = Group(title="")
        section.groups.append(group)
        note.sections.append(section)
        paragraph: list[str] = []

        def flush():
            if paragraph:
                item = parse_item(" ".join(paragraph), path, section.follow, para=True)
                if item:
                    group.items.append(item)
                paragraph.clear()

        for line in lines:
            s = line.strip()
            h = re.match(r"^(#{1,6})\s+(.*)$", s)
            bold = re.fullmatch(r"\*\*([^*]+)\*\*:?|__([^_]+)__:?", s)
            li = re.match(r"^(?:[-*+]|\d+[.)])(?:\s+(.*))?$", s)
            if h:
                flush()
                name = h.group(2).strip().strip("#").strip()
                lvl = LEVEL.match(name)
                section = Section(title=name, level=int(lvl.group(1)) if lvl else None,
                                  follow=kind == "note" and bool(FOLLOW_ALONG.search(name)))
                group = Group(title="")
                section.groups.append(group)
                note.sections.append(section)
            elif bold:
                flush()
                group = Group(title=(bold.group(1) or bold.group(2)).strip())
                section.groups.append(group)
            elif li:
                flush()
                item = parse_item(li.group(1) or "", path, section.follow)
                if item:
                    group.items.append(item)
            elif not s or s == "---":
                flush()
            elif URL.fullmatch(s) or EMBED.fullmatch(s):
                flush()
                item = parse_item(s, path, section.follow)
                if item:
                    group.items.append(item)
            else:
                paragraph.append(s)
        flush()

        # "By Chris Heria" on its own line: the creator, shown as "With" on the page
        creator = str(props.get("creator") or "")
        for s_ in note.sections:
            for g in s_.groups:
                for it in list(g.items):
                    m_by = re.fullmatch(r"<?(?:By|Par|Di|Von)\s+(.+?)>?", re.sub(r"<[^>]+>", "", it.html).strip()) if it.kind == "text" else None
                    if m_by and not creator:
                        creator = html.unescape(m_by.group(1)).strip()
                        g.items.remove(it)

        if kind in ("session", "warm-up", "flow"):
            url = str(props.get("video") or "")
            yt = youtube(url)
            if not yt:   # no `video:` property: use the first video in the text
                first_vid = next((i for i in note.items if i.kind == "video"), None)
                if first_vid:
                    url, yt = first_vid.url, (first_vid.vid, first_vid.start)
                    for s in note.sections:
                        for g in s.groups:
                            if first_vid in g.items:
                                g.items.remove(first_vid)
            if yt:
                note.main = Item(kind="video", title=title, url=url, vid=yt[0], start=yt[1],
                                 minutes=as_int(props.get("duration")),
                                 channel=creator or channel(url) or "", follow=kind == "session")
            elif kind == "session":
                warnings.append(f"{rel}: session without a YouTube video")

        for s in note.sections:
            s.groups = [g for g in s.groups if g.items]
        note.sections = [s for s in note.sections if s.groups]

        prop_img = str(props.get("image") or "").strip().strip("\"'")
        if prop_img:
            prop_img = re.sub(r"^!?\[\[|(\|[^\]]*)?\]\]$", "", prop_img)
            found = media_url(prop_img)
            if found and found[1] in IMAGE_EXT and found[0] not in {i.url for i in note.items if i.kind == "image"}:
                first = note.sections[0] if note.sections and not note.sections[0].title else None
                if first is None:
                    first = Section(title="")
                    note.sections.insert(0, first)
                if not first.groups:
                    first.groups.append(Group(title=""))
                first.groups[0].items.insert(0, Item(kind="image", url=found[0]))
            elif not found:
                warnings.append(f"{rel}: can't find image {prop_img}")

        for i in note.items + ([note.main] if note.main else []):
            i.note = note
        return note

    # ---- read everything ---------------------------------------------------
    notes: list[Note] = []
    held = 0
    for p in sorted(content.rglob("*.md")):
        rel = p.relative_to(content)
        if hidden_path(rel) or any(part.lower() in IGNORED_DIRS for part in rel.parts[:-1]):
            continue
        if is_private(p.read_text(encoding="utf-8", errors="replace")):
            held += 1
            continue
        notes.append(read_note(p))
    # Addresses: a note's `id:` (made by the template, never changes) names its page,
    # so renaming a note doesn't break links. Without an id, the address follows the name.
    used: set[str] = set()

    def unique(base: str) -> str:
        slug, k = base, 2
        while slug in used:
            slug, k = f"{base}-{k}", k + 1
        used.add(slug)
        return slug

    for n in notes:
        nid = str(n.props.get("id") or "").strip().strip("'\"")
        n.slug = None
        if nid and ID_RE.fullmatch(nid) and nid not in used:
            used.add(nid)
            n.slug = nid
        elif nid:
            why = "is used by another note too" if nid in used else "has characters an address can't use"
            warnings.append(f"{n.rel}: id {nid} {why}; its address follows its name instead")
        elif n.kind != "note":
            warnings.append(f"{n.rel}: no id yet, so its address follows its name")
    for n in notes:
        if n.slug is None:
            n.slug = unique(slugify(n.title))
    # the old, name-based address of a note with an id still works: it redirects
    for n in notes:
        alias = slugify(n.title)
        n.alias = unique(alias) if n.slug != alias and alias not in used else None
    by_title = {fold(n.path.stem): n for n in notes} | {fold(n.title): n for n in notes}

    def find(ref) -> Note | None:
        m = WIKILINK.search(str(ref or ""))
        name = m.group(1) if m else str(ref or "").strip()
        n = by_title.get(fold(name)) if name else None
        if name and not n:
            warnings.append(f"link to a missing (or private) note: [[{name}]]")
        return n

    for n in notes:
        n.easier = [x for x in (find(r) for r in (n.props.get("easier") if isinstance(n.props.get("easier"), list)
                                                 else [n.props.get("easier")])) if x]
        n.harder = [x for x in (find(r) for r in (n.props.get("harder") if isinstance(n.props.get("harder"), list)
                                                 else [n.props.get("harder")])) if x]
        n.focused_by = []
    # `focus: "[[handstand_press]]"` on a video: the movement, stretch… it is mainly about.
    # That note then lists every video focused on it.
    for n in notes:
        f = n.props.get("focus")
        n.focus = [x for x in (find(r) for r in (f if isinstance(f, list) else [f])) if x and x is not n]
        for target in n.focus:
            target.focused_by.append(n)
    for n in notes:
        n.focused_by.sort(key=lambda o: (o.main.minutes if o.main and o.main.minutes else 999, fold(o.title)))

    # ---- write -------------------------------------------------------------
    if out.exists():
        shutil.rmtree(out)
    (out / "notes").mkdir(parents=True)
    shutil.copytree(HERE / "static", out / "static")
    env = Environment(loader=FileSystemLoader(HERE / "templates"), autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    asset_version = hashlib.sha1(b"".join(p.read_bytes() for p in sorted((HERE / "static").iterdir()))).hexdigest()[:8]

    def resolve(s: str, root: str) -> str:
        def rep(m):
            name = html.unescape(m.group(1))
            n = by_title.get(fold(name))
            if not n:
                warnings.append(f"link to a missing (or private) note: [[{name}]]")
                return "#"
            return f"{root}notes/{n.slug}.html"
        return re.sub(r"@@note:(.*?)@@", rep, s).replace("@@root@@", root)

    env.filters["resolve"] = resolve

    by_level = lambda n: (n.level or 9, fold(n.title))
    movements = sorted([n for n in notes if n.kind == "movement"], key=by_level)
    stretches = sorted([n for n in notes if n.kind == "stretching"], key=by_level)
    mobility = sorted([n for n in notes if n.kind == "mobility"], key=by_level)
    by_length = lambda n: (n.main is None, (n.main.minutes if n.main else None) is None,
                           (n.main.minutes if n.main else 0) or 0, fold(n.title))
    warmups = sorted([n for n in notes if n.kind == "warm-up"], key=by_length)
    flows = sorted([n for n in notes if n.kind == "flow"], key=by_length)
    sessions = [n.main for n in notes if n.kind == "session" and n.main]
    sessions += [i for n in notes if n.kind == "note" for i in n.items if i.follow and i.kind == "video"]
    sessions.sort(key=lambda i: (i.minutes is None, i.minutes or 0, fold(i.title)))
    others = sorted([n for n in notes if n.kind == "note" and n.sections], key=lambda n: (-len(n.videos), fold(n.title)))

    muscle_count: dict[str, int] = {}
    for n in notes:
        if n.kind == "muscle":
            continue
        for m in n.muscles:
            muscle_count[m] = muscle_count.get(m, 0) + 1
    muscles = sorted(muscle_count, key=lambda m: (-muscle_count[m], m))
    keys = set(muscles) | {e for n in notes for e in n.equipment} | {"_"}
    labels = {k: {l: label(k, l) for l in LANGUAGES} for k in sorted(keys)}

    # ---- muscles: a page for every muscle word used in the notes, with the body map.
    # A note with `type: muscle` and `muscle: <word>` adds a description and an
    # illustration (a looping clip, a picture or a video) to that muscle's page.
    import bodymap
    muscle_notes: dict = {}
    for n in notes:
        if n.kind == "muscle":
            key = str(n.props.get("muscle") or n.path.stem).strip().lower()
            if key in muscle_notes:
                warnings.append(f"{n.rel}: another note already describes the muscle {key}")
            muscle_notes.setdefault(key, n)
    muscle_pages = {m: slugify(m) for m in muscles}
    for key in muscle_notes:
        muscle_pages.setdefault(key, slugify(key))
    region_links, region_titles = {}, {}
    for region, words in bodymap.CLICK.items():
        word = next((w for w in words if w in muscle_pages), None)
        if word:
            region_links[region] = f"muscles/{muscle_pages[word]}.html"
            region_titles[region] = label(word)

    # joints: a page for every joint word the notes use in `joints:` (mobility notes)
    joint_count: dict[str, int] = {}
    for n in notes:
        for j in n.joints:
            joint_count[j] = joint_count.get(j, 0) + 1
    joint_pages = {j: slugify(j) for j in joint_count}
    joint_links, joint_titles = {}, {}
    for j in joint_pages:
        dot = bodymap.joint_of(j)
        if dot and dot not in joint_links:
            joint_links[dot] = f"joints/{joint_pages[j]}.html"
            joint_titles[dot] = label(j)

    def body_map(active=(), root="", size="", joints=None):
        if joints is not None:     # a joint view: muscles quiet, joints as dots
            dots = sorted({bodymap.joint_of(j) for j in joints} - {None})
            return bodymap.svg([], region_links, region_titles, root=root, size=size,
                               joints=dots, joint_links=joint_links, joint_titles=joint_titles)
        # a broad word ("legs") next to precise ones ("quads", "glutes"): show the precise ones
        sets = {m: set(bodymap.regions_for(m)) for m in active if bodymap.regions_for(m)}
        keep = [m for m, rs in sets.items()
                if not any(o != m and sets[o] < rs for o in sets)]
        regions = sorted({r for m in keep for r in sets[m]})
        return bodymap.svg(regions, region_links, region_titles, root=root, size=size)

    env.filters["joint_of"] = bodymap.joint_of
    env.filters["regions_for"] = bodymap.regions_for
    env.globals.update(muscle_pages=muscle_pages, joint_pages=joint_pages, body_map=body_map,
                       regions_for=bodymap.regions_for, joint_of=bodymap.joint_of)
    keys |= set(joint_pages)
    labels = {k: {l: label(k, l) for l in LANGUAGES} for k in sorted(keys)}

    common = dict(site_title=SITE_TITLE, tagline=SITE_TAGLINE[LANGUAGES[0]], languages=LANGUAGES,
                  lang=LANGUAGES[0], site_url=SITE_URL, asset_version=asset_version, label=label,
                  page_i18n=json.dumps({"languages": LANGUAGES, "tagline": SITE_TAGLINE, "labels": labels},
                                       ensure_ascii=False).replace("</", "<\\/"))

    (out / "index.html").write_text(env.get_template("index.html").render(
        **common, root="", movements=movements, mobility=mobility, stretches=stretches, warmups=warmups, flows=flows, sessions=sessions, others=others, muscles=muscles,
        muscle_count=muscle_count, video_count=len({i.vid for n in notes for i in n.videos})), encoding="utf-8")
    (out / "muscles").mkdir()
    session_notes = [n for n in notes if n.kind == "session"]
    for key, slug in muscle_pages.items():
        groups = [("follow", "Follow-along workouts", [n for n in session_notes if key in n.muscles]),
                  ("warmups", "Warm-up", [n for n in warmups if key in n.muscles]),
                  ("movements", "Movements", [n for n in movements if key in n.muscles]),
                  ("mob_title", "Mobility", [n for n in mobility if key in n.muscles]),
                  ("stretches", "Stretching", [n for n in stretches if key in n.muscles]),
                  ("flows", "Flow", [n for n in flows if key in n.muscles]),
                  ("notes", "Notes", [n for n in others if key in n.muscles])]
        (out / "muscles" / f"{slug}.html").write_text(env.get_template("muscle.html").render(
            **common, root="../", key=key, mnote=muscle_notes.get(key), map_html=body_map([key], "../"),
            groups=[g for g in groups if g[2]], total=sum(len(g[2]) for g in groups)), encoding="utf-8")
    (out / "joints").mkdir()
    for key, slug in joint_pages.items():
        groups = [(k_, t_, [n for n in pool_ if key in n.joints]) for k_, t_, pool_ in (
            ("mob_title", "Mobility", mobility), ("warmups", "Warm-up", warmups), ("movements", "Movements", movements),
            ("stretches", "Stretching", stretches), ("follow", "Follow-along workouts", session_notes),
            ("flows", "Flow", flows), ("notes", "Notes", others))]
        (out / "joints" / f"{slug}.html").write_text(env.get_template("muscle.html").render(
            **common, root="../", key=key, mnote=None, is_joint=True, map_html=body_map((), "../", joints=[key]),
            groups=[g for g in groups if g[2]], total=sum(len(g[2]) for g in groups)), encoding="utf-8")
    muscle_list = sorted(muscle_pages, key=lambda m: (-muscle_count.get(m, 0), label(m)))
    joint_list = sorted(joint_pages, key=lambda j: (-joint_count[j], label(j)))
    (out / "muscles" / "index.html").write_text(env.get_template("muscles.html").render(
        **common, root="../", muscle_list=muscle_list, muscle_count=muscle_count,
        joint_list=joint_list, joint_count=joint_count, map_html=body_map((), "../", "index", joints=[])),
        encoding="utf-8")

    for n in notes:
        if n.kind == "muscle":        # its page is the muscle's page
            key = str(n.props.get("muscle") or n.path.stem).strip().lower()
            to = html.escape(f"../muscles/{muscle_pages[key]}.html")
            for name in filter(None, (n.slug, n.alias)):
                (out / "notes" / f"{name}.html").write_text(
                    f'<!doctype html><html><head><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={to}">'
                    f'<link rel="canonical" href="{to}"></head><body><a href="{to}">{html.escape(n.title)}</a></body></html>\n',
                    encoding="utf-8")
            continue
        pool = {"stretching": stretches, "mobility": mobility, "warm-up": warmups, "flow": flows}.get(n.kind, movements)
        related = [o for o in pool if o is not n and set(o.muscles) & set(n.muscles)
                   and o not in n.easier + n.harder][:4]
        if n.alias:
            to = html.escape(n.slug + ".html")
            (out / "notes" / f"{n.alias}.html").write_text(
                f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(n.title)}</title>'
                f'<link rel="canonical" href="{to}"><meta name="robots" content="noindex">'
                f'<meta http-equiv="refresh" content="0; url={to}">'
                f'<script>location.replace("{to}" + location.hash)</script></head>'
                f'<body><a href="{to}">{html.escape(n.title)}</a></body></html>\n', encoding="utf-8")
        (out / "notes" / f"{n.slug}.html").write_text(env.get_template("note.html").render(
            **common, root="../", note=n, related=related), encoding="utf-8")
    # ---- workout builder: every movement, stretch, warm-up, flow and session, as data for the page
    default_minutes = {"movement": 2, "mobility": 2, "stretching": 2}
    library = []
    for kind, group in (("warm-up", warmups), ("session", [n for n in notes if n.kind == "session"]),
                        ("movement", movements), ("mobility", mobility), ("stretching", stretches), ("flow", flows)):
        for n in sorted(group, key=lambda n: fold(n.title)):
            vids, imgs = n.videos, n.images
            thumb = vids[0].thumb if vids else (imgs[0].url if imgs else "")
            mins = n.main.minutes if n.main and n.main.minutes else None
            library.append({"id": n.slug, "a": n.alias or "", "t": n.title, "k": kind,
                            "m": mins or default_minutes.get(kind, 5), "fixed": bool(mins),
                            "th": thumb, "loc": bool(thumb and not vids),
                            "mu": n.muscles, "by": n.main.channel if n.main else ""})
    (out / "builder.html").write_text(env.get_template("builder.html").render(
        **common, root="", library=json.dumps(library, ensure_ascii=False).replace("</", "<\\/"),
        kinds=[k for k in ("warm-up", "session", "movement", "mobility", "stretching", "flow") if any(i["k"] == k for i in library)]),
        encoding="utf-8")

    (out / "404.html").write_text(env.get_template("404.html").render(
        **common, root=SITE_URL.rstrip("/") + "/"), encoding="utf-8")
    (out / "media").mkdir(exist_ok=True)
    for src, dst in media.items():
        shutil.copy2(src, out / dst)
    (out / ".nojekyll").write_text("")

    print(f"Built {len(movements)} movements, {len(mobility)} mobility, {len(stretches)} stretches, {len(warmups)} warm-ups, {len(flows)} flows, {len(sessions)} sessions, {len(others)} other notes, "
          f"{len(media)} media files -> {out}")
    if held:
        print(f"  {held} notes marked publish: false or draft: true were left out")
    for n in notes:
        if not n.sections and not n.main:
            print(f"  empty, still listed: {n.rel}")
    for w in dict.fromkeys(warnings):
        print(f"  warning: {w}")


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--content", type=Path, default=HERE / "content")
    ap.add_argument("--out", type=Path, default=HERE / "_site")
    ap.add_argument("--serve", action="store_true", help="preview on http://localhost:8000")
    a = ap.parse_args()
    if not a.content.is_dir():
        sys.exit(f"No notes folder at {a.content}")
    build_site(a.content.resolve(), a.out)
    if a.serve:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(a.out))
        print("Serving on http://localhost:8000 (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()


if __name__ == "__main__":
    main()
