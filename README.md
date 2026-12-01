# calisthenics

A static site built from the calisthenics notes of the Obsidian vault.

```
learn/sport/calisthenics  ── sync (in learn) ──▶  content/  ── build (deploy.yml) ──▶  user-test124.github.io/calisthenics
```

- `content/` is filled automatically by the sync in the `learn` repo, so don't edit it here: changes would be overwritten.
- A push to `main` builds the site and publishes it with GitHub Pages (Settings → Pages → Source: **GitHub Actions**).

## Keeping notes private

Nothing below ever leaves the vault (the sync skips it before pushing here):

- a note with `publish: false` in its properties;
- any folder whose name starts with `_` (`_private/`, `_archive/`…);
- pictures and videos that no published note embeds.

## Writing notes

Use the two templates in the vault (`templates/Calisthenics Movement.md` and `templates/Calisthenics Session.md`).

**Movement**: one note per exercise.

| Property | Example | On the site |
| --- | --- | --- |
| `type` | `movement` | Listed under Movements |
| `muscles` | `[legs, quads]` | Body-part tabs on the home page |
| `level` | `1`, `2` or `3` | Beginner / Intermediate / Advanced |
| `equipment` | `[none]`, `[rings]`, `[bar, band]` | Shown on the card and the page |
| `easier` / `harder` | `"[[Cossack Squat]]"` | Progression links at the bottom |

Body: a short description, then `## Videos` (one `- name - link` per line) and `## Key points`.

**Session**: one note per follow-along video.

| Property | Example |
| --- | --- |
| `type` | `session` |
| `video` | `https://www.youtube.com/watch?v=…` |
| `creator` | `Chris Heria` |
| `duration` | `10` (minutes, for the duration filter) |
| `muscles`, `level`, `equipment` | as above |

Body: free text about the workout.

Muscle and equipment names show translated when they're in `LABELS` at the top of `build.py` (back, chest, shoulders, arms, core, abs, obliques, legs, quads, hamstrings, glutes, mobility, posture, full-body, skills; none, bar, rings, parallettes, chair, wall, towel, band). Other words show as written.

Notes without `type:` (the older ones) still show: headings become sections, `### Difficulty 2` shows as a level, list items with a YouTube link become playable cards, and "Follow-along" sections join the workout list.

## Preview on your computer

```sh
pip install -r requirements.txt
python build.py --content path/to/sport/calisthenics --serve
# open http://localhost:8000
```

The build lists notes that are still empty and links to notes it can't find.
