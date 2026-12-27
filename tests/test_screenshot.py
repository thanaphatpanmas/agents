import json
import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path

from support import SKILLS, Sandbox

# Stands in for playwright-cli: prints FAKE_RESULT for capture.js, or writes the PNGs compare.py asks for
FAKE_CLI = r'''#!/usr/bin/env python3
import json, os, re, sys
script = open(next(a for a in sys.argv if a.startswith("--filename="))[11:], encoding="utf-8").read()
pages = re.search(r"const pages = (\[.*?\]);", script, re.S)
if pages:
    for url, path in json.loads(pages.group(1)):
        open(path, "wb").write(bytes.fromhex(os.environ["FAKE_PNG"]))
else:
    print(os.environ.get("FAKE_RESULT", ""))
sys.exit(int(os.environ.get("FAKE_EXIT", "0")))
'''


def png(width, height=10):
    """A real, tiny PNG of the given size."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + b"\xff\xff\xff" * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def item(kind, name, side="after", width=1440, problems=()):
    file = f"{name}.png" if kind == "shot" else f"{side}/{name}.png"
    return {"file": file, "kind": kind, "name": name, "caption": f"{name} caption",
            "viewport": {"width": width, "height": 900}, "rings": 1, "problems": list(problems)}


class ScreenshotTests(Sandbox):
    def setUp(self):
        super().setUp()
        self.app = self.repo()
        self.story = self.app / ".story" / "124-invoices"
        self.shots = self.story / "screenshots"
        (self.story / "capture").mkdir(parents=True)
        self.steps = self.story / "capture" / "steps.js"
        self.steps.write_text("await shot('ac1', {});\n")
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        (bin_dir / "playwright-cli").write_text(FAKE_CLI.replace("python3", sys.executable, 1))
        (bin_dir / "playwright-cli").chmod(0o755)
        os.environ.update(PATH=f"{bin_dir}{os.pathsep}{os.environ['PATH']}", FAKE_PNG=png(2000, 20).hex())

    def run_script(self, name, *args, **env):
        return subprocess.run([sys.executable, "-B", SKILLS / "screenshot/scripts" / name, *map(str, args)],
                              cwd=self.app, text=True, capture_output=True, env={**os.environ, **env}, timeout=30)

    def capture(self, side="after", captured=(), problems=(), exit_code=0):
        for entry in captured:
            path = self.shots / entry["file"]
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(png(entry["viewport"]["width"]))
        result = json.dumps({"captured": list(captured), "problems": list(problems)})
        return self.run_script("capture.py", self.steps, "--session", "s", "--base-url", "http://localhost:1/",
                               "--side", side, FAKE_RESULT=result, FAKE_EXIT=str(exit_code))

    def record(self, side="after"):
        return json.loads((self.story / "capture" / f"steps.{side}.run.json").read_text())

    def gallery(self):
        result = self.run_script("gallery.py", self.shots)
        self.assertEqual(result.returncode, 0, result.stderr)
        return (self.shots / "index.html").read_text()

    def test_exit_code_and_record_follow_what_was_captured(self):
        shot = item("shot", "ac1")
        cases = [({"captured": [shot]}, 0, "ok"),
                 ({"captured": [shot], "problems": ['ac1: "1. total" matched nothing']}, 2, "partial"),
                 ({"exit_code": 1}, 1, "failed"),
                 ({}, 1, "failed")]
        for kwargs, code, status in cases:
            with self.subTest(status=status, code=code):
                result = self.capture(**kwargs)
                self.assertEqual(result.returncode, code, result.stdout + result.stderr)
                self.assertIn(f"status: {status}", result.stdout)
                self.assertEqual(self.record()["status"], status)
        self.assertEqual(self.record()["captured"], [])

    def test_gitignore_is_written_only_where_none_exists(self):
        (self.app / ".story" / ".gitignore").write_text("spec.md\n")
        result = self.capture(captured=[item("shot", "ac1")])
        self.assertEqual((self.app / ".story" / ".gitignore").read_text(), "spec.md\n")
        self.assertIn("warning: git would see", result.stderr)
        self.assertEqual((self.app / ".playwright-cli" / ".gitignore").read_text(), "*\n")
        (self.app / ".story" / ".gitignore").unlink()
        self.assertNotIn("warning", self.capture(captured=[item("shot", "ac1")]).stderr)
        self.assertEqual(self.git(self.app, "status", "--porcelain", "--untracked-files=all"), "")

    def test_gallery_shows_the_latest_run_split_by_viewport(self):
        (self.shots).mkdir()
        (self.shots / "ac1-renamed-away.png").write_bytes(png(1440))
        self.capture(captured=[item("shot", "ac1"), item("shot", "ac1-phone", width=375),
                               item("shot", "ac2", problems=['"1. total" is covered by something'])],
                     problems=['ac2: "1. total" is covered by something'])
        page = self.gallery()
        self.assertIn("<h3>Desktop (2)</h3>", page)
        self.assertIn("<h3>Mobile (1)</h3>", page)
        self.assertIn('alt="ac1 caption" width="1440" height="10"', page)
        self.assertIn("Check: 1 problem(s)", page)
        self.assertIn("is covered by something", page)
        self.assertNotIn('src="ac1-renamed-away.png"', page)
        self.assertIn("Not from the latest run (1)", page)
        self.assertIn('<html lang="en">', page)

    def test_a_pair_missing_from_the_latest_run_is_not_current(self):
        self.capture("before", captured=[item("pair", "01-list", "before"), item("pair", "02-detail", "before")])
        self.capture("after", captured=[item("pair", "01-list"), item("pair", "02-detail")])
        compare = self.run_script("compare.py", self.shots, "--session", "s")
        self.assertEqual(compare.returncode, 0, compare.stderr)
        self.assertIn("Before / after (2)", self.gallery())
        # The after side runs again without 02-detail; its old picture and pair stay on disk
        self.capture("after", captured=[item("pair", "01-list")])
        compare = self.run_script("compare.py", self.shots, "--session", "s")
        self.assertIn("skipped 02-detail: only on the before side", compare.stderr)
        page = self.gallery()
        self.assertIn("Before / after (1)", page)
        self.assertIn("Before only", page)
        self.assertNotIn('src="compare/02-detail.png"', page)
        self.assertNotIn('src="after/02-detail.png"', page)
        self.assertIn("Not from the latest run (2)", page)

    def test_pair_older_than_its_pictures_is_out_of_date(self):
        self.capture("before", captured=[item("pair", "01-list", "before")])
        self.capture("after", captured=[item("pair", "01-list")])
        self.run_script("compare.py", self.shots, "--session", "s")
        rendered = self.shots / "compare" / "01-list.png"
        os.utime(rendered, (rendered.stat().st_atime, rendered.stat().st_mtime - 60))
        self.assertIn("Out of date: run compare.py again", self.gallery())
        self.run_script("compare.py", self.shots, "--session", "s")
        self.assertNotIn("Out of date", self.gallery())

    def test_no_pairs_leaves_no_pair_from_an_earlier_compare(self):
        self.capture("before", captured=[item("pair", "01-list", "before")])
        self.capture("after", captured=[item("pair", "01-list")])
        self.run_script("compare.py", self.shots, "--session", "s")
        self.capture("after", captured=[item("pair", "03-new")])
        self.assertEqual(self.run_script("compare.py", self.shots, "--session", "s").returncode, 1)
        page = self.gallery()
        self.assertNotIn("Before / after", page)
        self.assertIn("After only", page)

    def test_folder_without_records_keeps_the_old_sections(self):
        for file in ("ac1.png", "before/01.png", "after/01.png", "compare/01.png", "after/02.png"):
            (self.shots / file).parent.mkdir(parents=True, exist_ok=True)
            (self.shots / file).write_bytes(png(800))
        (self.shots / "ac2.md").write_text("POST /x → 201 ส่งแล้ว")
        page = self.gallery()
        for title in ("Screenshots (1)", "Before / after (1)", "One side only (1)", "Text samples (1)"):
            self.assertIn(title, page)
        self.assertIn('<html lang="th">', page)
        self.assertNotIn("Not from the latest run", page)
