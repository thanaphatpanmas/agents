#!/usr/bin/env python3
"""Run a steps file in an open playwright-cli session and save its annotated screenshots.

usage: capture.py <steps.js> --session NAME --base-url URL [--side before|after]

Fills <story-dir>/capture/steps.js into capture.js and runs it. Images go to <story-dir>/screenshots/;
<story-dir>/capture/<steps>.<side>.run.json records what this run captured, so compare.py and the
gallery never take an image left from an earlier run for a current one. The output lists what was
captured and every problem. Exit 0: all captured; 2: captured, with problems; 1: the run failed.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def keep_out_of_git(folder: Path, *probes: str) -> None:
    """Ignore everything in folder unless it already has a .gitignore; warn when git would still see a probe."""
    folder.mkdir(parents=True, exist_ok=True)
    ignore = folder / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")
    for probe in probes:
        # Exit 1: not ignored; 128: not a git repo, nothing to keep out of
        check = subprocess.run(["git", "-C", str(folder), "check-ignore", "-q", str(folder / probe)],
                               capture_output=True)
        if check.returncode == 1:
            print(f"warning: git would see {folder / probe}; {ignore} lets it in", file=sys.stderr)


def result_of(output: str):
    """The {captured, problems} object capture.js returns, or None when the run didn't get that far."""
    for text in (output, *reversed(output.splitlines())):
        try:
            value = json.loads(text)
        except ValueError:
            continue
        if isinstance(value, dict) and "captured" in value:
            return value
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a steps file and save its annotated screenshots.")
    parser.add_argument("steps", type=Path, help=".story/<slug>/capture/steps.js")
    parser.add_argument("--session", required=True, help="an open playwright-cli session, signed in if needed")
    parser.add_argument("--base-url", required=True, help="where the app of this side runs")
    parser.add_argument("--side", choices=["before", "after"], default="after")
    args = parser.parse_args()

    steps = args.steps.resolve()
    story = steps.parent.parent
    # .story/ holds every story's working files; a folder anywhere else keeps only itself out
    home = story.parent if story.parent.name == ".story" else story
    keep_out_of_git(home, *(str(story.relative_to(home) / p) for p in ("screenshots/x.png", "capture/x.run.json")))
    keep_out_of_git(Path.cwd() / ".playwright-cli", "x.yml")

    script = Path(__file__).with_name("capture.js").read_text(encoding="utf-8")
    values = {
        "__OUT__": str(story / "screenshots"),
        "__SIDE__": args.side,
        "__BASE_URL__": args.base_url.rstrip("/"),
    }
    for placeholder, value in values.items():
        script = script.replace(f"'{placeholder}'", json.dumps(value))
    script = script.replace("// __STEPS__", steps.read_text(encoding="utf-8"))

    run = steps.with_name(f"{steps.stem}.{args.side}.run.js")
    run.write_text(script, encoding="utf-8")
    command = ["playwright-cli", "--raw", f"-s={args.session}", "run-code", f"--filename={run}"]
    finished = subprocess.run(command, capture_output=True, text=True)
    result = result_of(finished.stdout) if finished.returncode == 0 else None
    captured = result["captured"] if result else []
    problems = result["problems"] if result else []
    if result is None:
        status = "failed"
        print((finished.stdout + finished.stderr).strip(), file=sys.stderr)
    elif not captured:
        status = "failed"
        problems.append(f"nothing captured: the steps file has no shot or pair for the {args.side} side")
    else:
        status = "partial" if problems else "ok"

    # Written even when the run failed: images left from before must not pass for this run's
    record = {"steps": steps.name, "side": args.side, "status": status, "captured": captured, "problems": problems,
              "finished": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    steps.with_name(f"{steps.stem}.{args.side}.run.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"captured ({args.side}, {len(captured)}):")
    for item in captured:
        viewport = item.get("viewport") or {}
        print(f"  {item['file']}  {viewport.get('width')}x{viewport.get('height')}  {item['rings']} ring(s)")
    if problems:
        print(f"problems ({len(problems)}):")
        for problem in problems:
            print(f"  {problem}")
    print(f"status: {status}")
    return {"ok": 0, "partial": 2}.get(status, 1)


if __name__ == "__main__":
    sys.exit(main())
