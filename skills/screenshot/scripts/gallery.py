#!/usr/bin/env python3
"""One page with everything captured, for the user to look through.

usage: gallery.py <screenshots-dir>

Writes <dir>/index.html: the screenshots and rendered before/after pairs of the latest runs, split
into Desktop and Mobile and labelled with any problem the run reported, pages captured on one side
only, the text samples (<dir>/*.md), and a list of images on disk that no latest run made. Runs are
read from <story-dir>/capture/*.run.json and compare.pairs.json; with no run recorded (older
captures), every image in the folder is shown.
"""
import html
import json
import re
import struct
import sys
from pathlib import Path
from urllib.parse import quote

MOBILE = 768  # a viewport narrower than this is a phone
STYLE = """
:root{color-scheme:light dark;--ok:#1b5e20;--check:#8a4b00;--line:#8888}
@media (prefers-color-scheme:dark){:root{--ok:#81c784;--check:#ffb74d}}
body{box-sizing:border-box;max-width:1800px;margin:0 auto;padding:24px;font:16px/1.5 system-ui,sans-serif}
h2{margin:40px 0 8px;font-size:22px} h3{margin:24px 0 12px;font-size:18px}
figure{margin:0} figcaption{padding:6px 0;overflow-wrap:anywhere} figcaption ul{margin:4px 0;padding-left:20px}
.grid{display:grid;gap:24px;grid-template-columns:repeat(auto-fill,minmax(min(440px,100%),1fr));align-items:start}
.grid.wide{grid-template-columns:1fr} .grid.mobile{grid-template-columns:repeat(auto-fill,minmax(min(240px,100%),1fr))}
img{display:block;max-width:100%;height:auto;border:1px solid var(--line)}
a:focus-visible{outline:3px solid Highlight;outline-offset:3px}
.status{display:inline-block;margin-right:6px;padding:0 6px;border:1px solid;border-radius:4px;font-size:14px;font-weight:600}
.ok{color:var(--ok)} .check{color:var(--check)}
pre{margin:0;padding:12px;border:1px solid var(--line);overflow:auto;white-space:pre-wrap}
.hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
"""


def in_reading_order(name: str) -> list:
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", name)]


def size_of(png: Path) -> tuple:
    """Pixel size from the PNG header, so the page doesn't jump while images load."""
    with png.open("rb") as file:
        head = file.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else (0, 0)


def figure(root: Path, file: str, caption: str, status=None, notes=()) -> str:
    link = quote(file)
    width, height = size_of(root / file)
    size = f' width="{width}" height="{height}"' if width else ""
    label = f'<span class="status {status[0]}">{html.escape(status[1])}</span>' if status else ""
    listed = "".join(f"<li>{html.escape(note)}</li>" for note in notes)
    return (f'<figure><a href="{link}" target="_blank"><img src="{link}" alt="{html.escape(caption)}"{size}'
            f' loading="lazy"><span class="hidden"> (opens in a new tab)</span></a><figcaption>{label}'
            f'{html.escape(caption)} <code>{html.escape(file)}</code>{f"<ul>{listed}</ul>" if listed else ""}'
            f"</figcaption></figure>")


def checked(problems: list) -> tuple:
    return ("check", f"Check: {len(problems)} problem(s)") if problems else ("ok", "OK")


def section(title: str, entries: list, layout: str = "") -> str:
    """entries: (figure html, viewport width or None). With widths, Desktop and Mobile get their own group."""
    if not entries:
        return ""
    if all(width is None for _, width in entries):
        return f'<h2>{title} ({len(entries)})</h2><div class="grid {layout}">{"".join(f for f, _ in entries)}</div>'
    groups = [("Desktop", [f for f, w in entries if not w or w >= MOBILE], layout),
              ("Mobile", [f for f, w in entries if w and w < MOBILE], "mobile")]
    return f"<h2>{title} ({len(entries)})</h2>" + "".join(
        f'<h3>{name} ({len(items)})</h3><div class="grid {grid}">{"".join(items)}</div>'
        for name, items, grid in groups if items)


def width_of(item: dict):
    return (item.get("viewport") or {}).get("width")


def current(root: Path, capture: Path):
    """Sections built from the recorded runs, and the files they show."""
    runs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(capture.glob("*.run.json"))]
    record = capture / "compare.pairs.json"
    rendered = json.loads(record.read_text(encoding="utf-8"))["pairs"] if record.is_file() else []
    sides, shots = {"before": {}, "after": {}}, []
    for run in runs:
        for item in run["captured"]:
            if not (root / item["file"]).is_file():
                continue
            if item["kind"] == "pair":
                sides[run["side"]][item["name"]] = item
            elif run["side"] == "after":
                shots.append(item)
    shown = {item["file"] for item in shots} | {i["file"] for side in sides.values() for i in side.values()}

    pairs, paired = [], set()
    for pair in sorted(rendered, key=lambda p: in_reading_order(p["name"])):
        name, image = pair["name"], root / pair["file"]
        if not image.is_file() or name not in sides["before"] or name not in sides["after"]:
            continue
        paired.add(name)
        shown.add(pair["file"])
        sources = [root / sides[side][name]["file"] for side in ("before", "after")]
        status = checked(pair["problems"])
        if any(source.stat().st_mtime > image.stat().st_mtime for source in sources):
            status = ("check", "Out of date: run compare.py again")
        pairs.append((figure(root, pair["file"], pair["caption"], status, pair["problems"]), width_of(pair)))
    for name in sorted(sides["before"].keys() & sides["after"].keys() - paired, key=in_reading_order):
        item = sides["after"][name]
        pairs.append((figure(root, item["file"], name, ("check", "Not paired yet: run compare.py")), width_of(item)))
    one_side = [(figure(root, item["file"], item["name"], ("check", f"{side.title()} only"), item["problems"]),
                 width_of(item))
                for side, other in (("before", "after"), ("after", "before"))
                for name, item in sorted(sides[side].items(), key=lambda kv: in_reading_order(kv[0]))
                if name not in sides[other]]
    body = [
        section("Screenshots", [(figure(root, i["file"], i["caption"] or i["name"], checked(i["problems"]),
                                        i["problems"]), width_of(i))
                                for i in sorted(shots, key=lambda i: in_reading_order(i["name"]))]),
        section("Before / after", pairs, "wide"),
        section("One side only", one_side),
    ]
    return body, shown, bool(runs)


def unrecorded(root: Path, on_disk: list) -> list:
    """Captured before runs were recorded: every image counts, sorted by folder as it always was."""
    paired = {Path(f).stem for f in on_disk if f.startswith("compare/")}
    return [
        section("Screenshots", [(figure(root, f, Path(f).stem), None) for f in on_disk if "/" not in f]),
        section("Before / after", [(figure(root, f, Path(f).stem), None) for f in on_disk
                                   if f.startswith("compare/")], "wide"),
        section("One side only", [(figure(root, f, f"{Path(f).stem} ({f.split('/')[0]})"), None) for f in on_disk
                                  if f.startswith(("before/", "after/")) and Path(f).stem not in paired]),
    ]


def main() -> int:
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        print("usage: gallery.py <screenshots-dir>", file=sys.stderr)
        return 1
    root = Path(sys.argv[1]).resolve()
    on_disk = sorted((p.relative_to(root).as_posix() for folder in ("", "before", "after", "compare")
                      for p in (root / folder).glob("[!_]*.png")), key=in_reading_order)
    body, shown, recorded = current(root, root.parent / "capture")
    if not recorded:
        body, shown = unrecorded(root, on_disk), set(on_disk)
    samples = sorted(root.glob("*.md"), key=lambda p: in_reading_order(p.stem))
    texts = [sample.read_text(encoding="utf-8") for sample in samples]
    body.append(section("Text samples", [(f"<figure><figcaption>{html.escape(sample.stem)}</figcaption>"
                                          f"<pre>{html.escape(text)}</pre></figure>", None)
                                         for sample, text in zip(samples, texts)]))
    older = [f for f in on_disk if f not in shown]
    if older:
        body.append(f"<h2>Not from the latest run ({len(older)})</h2><p>Left from earlier runs; not shown as"
                    " current.</p><ul>" + "".join(f'<li><a href="{quote(f)}">{html.escape(f)}</a></li>' for f in older)
                    + "</ul>")
    content = "".join(body)
    if not content:
        print(f"nothing captured in {root}", file=sys.stderr)
        return 1
    problems = content.count('class="status check"')
    summary = f"{content.count('<figure>')} item(s)" + (f", {problems} to check" if problems else "") \
        + (f", {len(older)} older image(s) not shown" if older else "")
    # Thai captions read with a Thai voice; Thai text wins over the English around it
    lang = "th" if re.search("[\u0e00-\u0e7f]", content) else "en"
    title = html.escape(root.parent.name)
    page = root / "index.html"
    page.write_text(f'<!doctype html><html lang="{lang}"><meta charset="utf-8">'
                    f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>'
                    f"<style>{STYLE}</style><main><h1>{title}</h1><p>{summary}</p>{content}</main></html>",
                    encoding="utf-8")
    print(page)
    if problems or older:
        print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
