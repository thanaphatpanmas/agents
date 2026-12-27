"""Runs the screenshot scripts in a real playwright-cli browser. Opt in with RUN_BROWSER=1."""
import functools
import http.server
import os
import shutil
import struct
import subprocess
import sys
import threading
import unittest

from support import SKILLS, Sandbox

REAL_HOME = os.environ["HOME"]  # playwright-cli keeps its browsers and sessions there
PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><title>Invoices</title>
<main style="font: 16px system-ui; padding: 24px"><h1>Invoices</h1>
<label><input type="checkbox" {checked}> Hide cancelled</label>
<table><tr><td>INV-1</td><td>paid</td></tr><tr><td>INV-2</td><td>cancelled</td></tr></table>
<p style="width: 100%">Total: {total}</p></main>"""

STEPS = """await page.setViewportSize({ width: 1440, height: 900 });
await open('/');
await shot('ac1-total', {
  caption: 'AC1 — The total leaves out cancelled invoices',
  marks: [
    { loc: page.getByRole('checkbox', { name: 'Hide cancelled' }), note: 'checked on first open' },
    { loc: page.getByText(/^Total:/), note: 'leaves them out', fit: true },
    { loc: page.getByText('Not on this page'), note: 'missing on purpose' },
  ],
});
await pair('01-list', { marks: [{ loc: page.getByText(/^Total:/), note: 'total', fit: true }] });
await page.setViewportSize({ width: 375, height: 812 });
await open('/');
await pair('02-list', { marks: [{ loc: page.getByText(/^Total:/), note: 'total', fit: true }] });
"""


def width_of(path):
    with open(path, "rb") as file:
        return struct.unpack(">I", file.read(24)[16:20])[0]


@unittest.skipUnless(os.environ.get("RUN_BROWSER") == "1" and shutil.which("playwright-cli"), "set RUN_BROWSER=1")
class BrowserTests(Sandbox):
    def setUp(self):
        super().setUp()
        os.environ["HOME"] = REAL_HOME

    def serve(self, name, html):
        folder = self.root / name
        folder.mkdir()
        (folder / "index.html").write_text(html, encoding="utf-8")
        quiet = type("Quiet", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *args: None})
        handler = functools.partial(quiet, directory=str(folder))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}"

    def run_script(self, name, *args):
        return subprocess.run([sys.executable, "-B", SKILLS / "screenshot/scripts" / name, *map(str, args)],
                              cwd=self.app, text=True, capture_output=True, timeout=180)

    def test_capture_pairs_and_gallery_in_a_real_browser(self):
        self.app = self.repo()
        story = self.app / ".story" / "124-invoices"
        steps = story / "capture" / "steps.js"
        steps.parent.mkdir(parents=True)
        steps.write_text(STEPS, encoding="utf-8")
        before = self.serve("old", PAGE.format(checked="", total="4,450.50"))
        after = self.serve("new", PAGE.format(checked="checked", total="3,600.00"))
        session = f"skills-test-{os.getpid()}"
        opened = subprocess.run(["playwright-cli", f"-s={session}", "open", "about:blank"], cwd=self.app,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(opened.returncode, 0, opened.stdout + opened.stderr)
        self.addCleanup(subprocess.run, ["playwright-cli", f"-s={session}", "close"], cwd=self.app,
                        capture_output=True, timeout=60)

        result = self.run_script("capture.py", steps, "--session", session, "--base-url", before, "--side", "before")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.run_script("capture.py", steps, "--session", session, "--base-url", after)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('"3. missing on purpose" matched nothing', result.stdout)
        self.assertIn("status: partial", result.stdout)

        shots = story / "screenshots"
        captions = story / "capture" / "captions.json"
        captions.write_text('{"01-list": "Total 4,450.50 → 3,600.00"}', encoding="utf-8")
        result = self.run_script("compare.py", shots, "--session", session, "--captions", captions)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = self.run_script("gallery.py", shots)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        self.assertEqual(width_of(shots / "before" / "02-list.png"), width_of(shots / "after" / "02-list.png"))
        self.assertLess(width_of(shots / "after" / "02-list.png"), width_of(shots / "after" / "01-list.png"))
        self.assertTrue((shots / "ac1-total.png").is_file())
        self.assertFalse((shots / "before" / "ac1-total.png").exists())
        page = (shots / "index.html").read_text(encoding="utf-8")
        for text in ("<h3>Desktop (1)</h3>", "<h3>Mobile (1)</h3>", "Before / after (2)", "Check: 1 problem(s)",
                     "Total 4,450.50 → 3,600.00"):
            self.assertIn(text, page)
        self.assertEqual(self.git(self.app, "status", "--porcelain", "--untracked-files=all"), "")
        if os.environ.get("KEEP_OUTPUT"):  # to look at the images afterwards
            shutil.copytree(shots, os.environ["KEEP_OUTPUT"], dirs_exist_ok=True)
