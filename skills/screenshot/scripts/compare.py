#!/usr/bin/env python3
"""Pair before/after screenshots side by side.

usage: compare.py <screenshots-dir> --session NAME [--captions captions.json] [--before-label TEXT] [--after-label TEXT]

Reads <dir>/before/<name>.png and <dir>/after/<name>.png. Only images the latest run of each side
captured count, as recorded in <story-dir>/capture/*.run.json; without any record, every image in
the folders does. Writes <dir>/compare/_<name>.html for each name found on both sides, renders
<dir>/compare/<name>.png in the open playwright-cli session, and records the pairs in
<story-dir>/capture/compare.pairs.json for the gallery.
captions.json maps a name to the text of its red caption bar, e.g. "6 of 7 → 5.6 of 7".
"""
import argparse
import html
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def sides_of(root: Path) -> dict:
    """name -> run entry, per side, from the latest runs; None when no run was recorded."""
    runs = sorted((root.parent / "capture").glob("*.run.json"))
    if not runs:
        return {side: {p.stem: {"file": f"{side}/{p.name}"} for p in (root / side).glob("*.png")}
                for side in ("before", "after")}
    sides = {"before": {}, "after": {}}
    for run in runs:
        record = json.loads(run.read_text(encoding="utf-8"))
        for item in record["captured"]:
            if item["kind"] == "pair" and (root / item["file"]).is_file():
                sides[record["side"]][item["name"]] = item
    return sides


def main() -> int:
    parser = argparse.ArgumentParser(description="Pair before/after screenshots side by side.")
    parser.add_argument("dir", type=Path, help="screenshots folder holding before/ and after/")
    parser.add_argument("--session", required=True, help="an open playwright-cli session")
    parser.add_argument("--captions", type=Path, help="JSON object: screenshot name -> caption")
    parser.add_argument("--before-label", default="Before")
    parser.add_argument("--after-label", default="After")
    args = parser.parse_args()

    root = args.dir.resolve()
    captions = json.loads(args.captions.read_text(encoding="utf-8")) if args.captions else {}
    sides = sides_of(root)
    before, after = sides["before"], sides["after"]
    names = sorted(before.keys() & after.keys())
    for name in sorted(before.keys() ^ after.keys()):
        print(f"skipped {name}: only on the {'before' if name in before else 'after'} side", file=sys.stderr)

    out = root / "compare"
    record = root.parent / "capture" / "compare.pairs.json"
    record.parent.mkdir(exist_ok=True)
    pairs = [{"name": name, "file": f"compare/{name}.png", "caption": captions.get(name, name),
              "viewport": after[name].get("viewport") or before[name].get("viewport"),
              "problems": before[name].get("problems", []) + after[name].get("problems", [])} for name in names]

    def save(status: str) -> None:
        # Saved on failure too, so a pair rendered by an earlier run never passes for a current one
        record.write_text(json.dumps({"status": status, "pairs": pairs if status == "ok" else [],
                                      "finished": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                                     ensure_ascii=False, indent=2), encoding="utf-8")

    if not names:
        save("failed")
        print(f"no pairs: {root}/before and {root}/after share no .png names from their latest runs", file=sys.stderr)
        return 1

    out.mkdir(exist_ok=True)
    pages = []
    for pair in pairs:
        name = pair["name"]
        page = out / f"_{name}.html"
        page.write_text(f"""<!doctype html><meta charset="utf-8"><style>
body{{margin:0;width:max-content;max-width:2000px;font:16px sans-serif;background:#fff}}
.bar{{contain:inline-size;background:#d32f2f;color:#fff;font:700 22px sans-serif;padding:14px 20px}}
.row{{display:flex;gap:16px;padding:12px}} .col{{min-width:0}}
.label{{font:700 20px sans-serif;padding:6px 0}} .before .label{{color:#555}} .after .label{{color:#2e7d32}}
img{{max-width:100%;box-sizing:border-box;border:1px solid #ccc}}</style>
<div class="bar">{html.escape(pair["caption"])}</div><div class="row">
<div class="col before"><div class="label">{html.escape(args.before_label)}</div><img src="{(root / before[name]['file']).as_uri()}"></div>
<div class="col after"><div class="label">{html.escape(args.after_label)}</div><img src="{(root / after[name]['file']).as_uri()}"></div>
</div>""", encoding="utf-8")
        pages.append([page.as_uri(), str(out / f"{name}.png")])

    render = out / "render.js"
    render.write_text(f"""async page => {{
  const pages = {json.dumps(pages, ensure_ascii=False)};
  for (const [url, path] of pages) {{
    await page.setViewportSize({{ width: 2000, height: 900 }});
    await page.goto(url);
    await page.waitForLoadState('load');
    await page.locator('body').screenshot({{ path }});
  }}
  return `${{pages.length}} pairs`;
}}
""", encoding="utf-8")
    print(f"rendering {len(names)} pairs into {out}", flush=True)
    code = subprocess.run(["playwright-cli", "--raw", f"-s={args.session}", "run-code", f"--filename={render}"]).returncode
    save("ok" if code == 0 else "failed")
    return code


if __name__ == "__main__":
    sys.exit(main())
