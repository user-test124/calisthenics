"""A simple front/back body map, drawn for this site, as inline SVG.

Each region is a muscle group. `svg(active, links, titles)` returns the drawing with
the regions in `active` highlighted, each region linking to the page in `links`.
"""
from __future__ import annotations

from html import escape

# ---- shapes, drawn for the right half of a 200-wide figure, mirrored for the left
OUTLINE = [(108, 52), (110, 62), (128, 66), (142, 74), (150, 86), (156, 110), (160, 140), (162, 150),
           (166, 180), (168, 205), (170, 222), (164, 232), (158, 226), (156, 206), (152, 180), (146, 152),
           (140, 120), (134, 104), (132, 130), (126, 170), (132, 195), (134, 230), (130, 275), (126, 295),
           (128, 330), (122, 370), (116, 392), (122, 408), (106, 410), (104, 396), (106, 370), (104, 330),
           (104, 298), (102, 250), (100, 212)]

FRONT = {   # region: polygon (right half), mirrored unless listed in CENTRAL
    "neck": [(102, 54), (108, 54), (112, 66), (106, 68)],
    "traps": [(108, 56), (110, 62), (127, 66), (113, 69)],
    "deltoid": [(128, 67), (142, 73), (150, 87), (150, 102), (141, 101), (134, 87), (127, 77)],
    "chest": [(101, 72), (126, 72), (135, 86), (133, 104), (118, 110), (101, 108)],
    "biceps": [(138, 104), (149, 104), (155, 124), (155, 142), (148, 146), (142, 128)],
    "forearms": [(148, 152), (161, 152), (165, 180), (166, 200), (156, 202), (152, 180)],
    "abs": [(92, 112), (108, 112), (110, 176), (100, 184), (90, 176)],
    "obliques": [(111, 112), (124, 110), (129, 132), (125, 168), (116, 182), (111, 177)],
    "hip_flexors": [(103, 184), (116, 184), (124, 196), (111, 205), (103, 200)],
    "adductors": [(101, 214), (110, 203), (110, 238), (108, 262), (103, 258), (101, 240)],
    "quads": [(112, 202), (128, 198), (133, 228), (129, 272), (122, 290), (111, 292), (109, 262), (112, 238)],
    "shins": [(110, 302), (122, 302), (124, 330), (118, 372), (112, 372), (110, 332)],
}
BACK = {
    "traps": [(100, 52), (110, 58), (128, 66), (118, 80), (108, 112), (100, 124), (92, 112), (82, 80), (72, 66), (90, 58)],
    "deltoid": FRONT["deltoid"],
    "triceps": FRONT["biceps"],
    "forearms": FRONT["forearms"],
    "lats": [(106, 118), (118, 84), (132, 96), (133, 118), (127, 146), (111, 166), (105, 158)],
    "lower_back": [(91, 150), (109, 150), (111, 186), (100, 192), (89, 186)],
    "glutes": [(101, 193), (116, 187), (131, 196), (133, 222), (118, 232), (102, 228)],
    "hamstrings": [(104, 235), (129, 231), (131, 268), (124, 292), (110, 292), (104, 262)],
    "calves": [(108, 300), (126, 300), (128, 330), (119, 362), (110, 352), (106, 325)],
}
CENTRAL = {"abs", "lower_back"}
SYMMETRIC_ALREADY = {("back", "traps")}

# ---- joints, as dots: name -> [(view, x, y)] on a 200-wide figure (both sides listed)
JOINTS = {
    "neck": [("front", 100, 57), ("back", 100, 57)],
    "shoulder": [("front", 62, 74), ("front", 138, 74), ("back", 62, 74), ("back", 138, 74)],
    "elbow": [("front", 47, 150), ("front", 153, 150), ("back", 47, 150), ("back", 153, 150)],
    "wrist": [("front", 34, 206), ("front", 166, 206), ("back", 34, 206), ("back", 166, 206)],
    "spine": [("back", 100, 96), ("back", 100, 122), ("back", 100, 148), ("back", 100, 172)],
    "hip": [("front", 77, 196), ("front", 123, 196), ("back", 77, 196), ("back", 123, 196)],
    "knee": [("front", 82, 296), ("front", 118, 296), ("back", 82, 296), ("back", 118, 296)],
    "ankle": [("front", 85, 386), ("front", 115, 386), ("back", 85, 386), ("back", 115, 386)],
}
JOINT_WORDS = {   # words the notes may use -> joint
    "neck": "neck", "cervical": "neck", "shoulder": "shoulder", "shoulders": "shoulder",
    "elbow": "elbow", "elbows": "elbow", "wrist": "wrist", "wrists": "wrist",
    "spine": "spine", "back": "spine", "thoracic": "spine", "thoracic spine": "spine", "lumbar": "spine",
    "hip": "hip", "hips": "hip", "knee": "knee", "knees": "knee", "ankle": "ankle", "ankles": "ankle",
}


def joint_of(word: str) -> str | None:
    return JOINT_WORDS.get((word or "").lower())


# ---- which regions a muscle word in the notes covers
REGIONS_OF = {
    "chest": ["chest"], "pecs": ["chest"],
    "shoulders": ["deltoid"], "deltoid": ["deltoid"], "deltoids": ["deltoid"],
    "arms": ["biceps", "triceps", "forearms"], "biceps": ["biceps"], "triceps": ["triceps"],
    "forearms": ["forearms"], "wrists": ["forearms"],
    "abs": ["abs"], "obliques": ["obliques"], "core": ["abs", "obliques", "lower_back"],
    "back": ["lats", "traps", "lower_back"], "lats": ["lats"], "lower-back": ["lower_back"],
    "trapezius": ["traps"], "trapezoid": ["traps"], "traps": ["traps"], "neck": ["neck"],
    "legs": ["quads", "adductors", "hamstrings", "glutes", "calves", "shins", "hip_flexors"],
    "quads": ["quads"], "hamstrings": ["hamstrings"], "glutes": ["glutes"], "adductors": ["adductors"],
    "calves": ["calves"], "hip flexor": ["hip_flexors"], "hip-flexors": ["hip_flexors"], "hip flexors": ["hip_flexors"],
}
ALL = sorted({r for d in (FRONT, BACK) for r in d})
REGIONS_OF["full-body"] = ALL

# ---- what a click on a region opens: the first of these words that has a page
CLICK = {
    "chest": ["chest", "pecs"], "deltoid": ["deltoid", "deltoids", "shoulders"],
    "biceps": ["biceps", "arms"], "triceps": ["triceps", "arms"], "forearms": ["forearms", "wrists", "arms"],
    "abs": ["abs", "core"], "obliques": ["obliques", "core"], "lower_back": ["lower-back", "back", "core"],
    "lats": ["lats", "back"], "traps": ["trapezius", "trapezoid", "traps", "back", "shoulders"],
    "neck": ["neck"], "hip_flexors": ["hip flexor", "hip-flexors", "hip flexors", "legs"],
    "quads": ["quads", "legs"], "adductors": ["adductors", "legs"], "hamstrings": ["hamstrings", "legs"],
    "glutes": ["glutes", "legs"], "calves": ["calves", "legs"], "shins": ["legs"],
}


def regions_for(muscle: str) -> list[str]:
    return REGIONS_OF.get((muscle or "").lower(), [])


def _mirror(pts):
    return [(200 - x, y) for x, y in pts]


def _smooth(pts, rounds=2):
    """Chaikin corner cutting: softer, more organic shapes."""
    for _ in range(rounds):
        out = []
        for i, (x1, y1) in enumerate(pts):
            x2, y2 = pts[(i + 1) % len(pts)]
            out += [(0.75 * x1 + 0.25 * x2, 0.75 * y1 + 0.25 * y2), (0.25 * x1 + 0.75 * x2, 0.25 * y1 + 0.75 * y2)]
        pts = out
    return pts


def _d(pts, dx=0, smooth=True):
    pts = _smooth(pts) if smooth else pts
    return "M" + " L".join(f"{x + dx:.1f},{y:.1f}" for x, y in pts) + " Z"


def _outline(dx):
    right = OUTLINE
    left = list(reversed(_mirror(OUTLINE)))
    return _d(right + left, dx, smooth=False)


def svg(active=(), links=None, titles=None, label_front="Front", label_back="Back", size="", root="",
        joints=None, joint_links=None, joint_titles=None):
    """Front and back views side by side. `links`: region -> href; `titles`: region -> name.
    `joints`: None hides the joint dots; otherwise the joints to highlight (dots link via `joint_links`)."""
    active, links, titles = set(active), links or {}, titles or {}
    joint_links, joint_titles = joint_links or {}, joint_titles or {}
    out = [f'<svg class="bodymap{(" " + size) if size else ""}" viewBox="0 0 440 455" role="img" '
           f'xmlns="http://www.w3.org/2000/svg" aria-label="{escape(label_front)} / {escape(label_back)}">']
    for view, regions, dx, label in (("front", FRONT, 0, label_front), ("back", BACK, 240, label_back)):
        out.append(f'<g class="view view-{view}">')
        out.append(f'<ellipse class="bm-body" cx="{100 + dx}" cy="30" rx="18" ry="22"/>')
        out.append(f'<path class="bm-body" d="{_outline(dx)}"/>')
        for name, pts in regions.items():
            shapes = [pts] if name in CENTRAL or (view, name) in SYMMETRIC_ALREADY else [pts, _mirror(pts)]
            d = " ".join(_d(p, dx) for p in shapes)
            cls = "bm-m" + (" on" if name in active else "")
            title = f"<title>{escape(titles[name])}</title>" if name in titles else ""
            path = f'<path class="{cls}" data-region="{name}" d="{d}">{title}</path>'
            href = links.get(name)
            out.append(f'<a href="{escape(root + href)}">{path}</a>' if href else path)
        if view == "front":   # a few lines to read the drawing: six-pack, knees
            out.append(f'<path class="bm-line" d="M{100+dx},114 L{100+dx},178 M{92+dx},134 L{108+dx},134 '
                       f'M{91+dx},155 L{109+dx},155"/>')
        if joints is not None:
            for name, spots in JOINTS.items():
                dots = "".join(f'<circle cx="{x + dx}" cy="{y}" r="{7 if name != "spine" else 6}"/>'
                               for v, x, y in spots if v == view)
                if not dots:
                    continue
                cls = "bm-j" + (" on" if name in joints else "")
                title = f"<title>{escape(joint_titles[name])}</title>" if name in joint_titles else ""
                g = f'<g class="{cls}" data-joint="{name}">{title}{dots}</g>'
                href = joint_links.get(name)
                out.append(f'<a href="{escape(root + href)}">{g}</a>' if href else g)
        key = "bm_front" if view == "front" else "bm_back"
        out.append(f'<text class="bm-label" x="{100 + dx}" y="448" text-anchor="middle" data-i18n="{key}">{escape(label)}</text>')
        out.append('</g>')
    out.append('</svg>')
    return "".join(out)
