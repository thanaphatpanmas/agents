"""Run the installed-style scripts against isolated, local Git fixtures."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SKILLS = Path(os.environ.get("SKILLS_ROOT", Path(__file__).resolve().parents[1] / "skills"))


class Sandbox(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "GH_", "GLAB_"))}
        env.update(HOME=str(self.root), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                   GIT_TERMINAL_PROMPT="0", TZ="Asia/Bangkok", PYTHONDONTWRITEBYTECODE="1")
        environment = patch.dict(os.environ, env, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

    def git(self, repo, *args, **env):
        return subprocess.check_output(["git", "-C", repo, *args], text=True, env={**os.environ, **env}).strip()

    def repo(self, name="app"):
        repo = self.root / name
        repo.mkdir()
        self.git(repo, "init", "-q", "-b", "main")
        self.git(repo, "config", "user.name", "Test Dev")
        self.git(repo, "config", "user.email", "dev@example.invalid")
        return repo

    def commit(self, repo, path, content, subject="fix: update", when="2026-10-12T15:00:00+07:00", **env):
        file = repo / path
        file.parent.mkdir(exist_ok=True, parents=True)
        file.write_text(content)
        self.git(repo, "add", "--", path)
        self.git(repo, "commit", "-qm", subject, **{"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when, **env})
        return self.git(repo, "rev-parse", "HEAD")

    def script(self, name, *args, code=0):
        result = subprocess.run([sys.executable, "-B", SKILLS / name, *args],
                                cwd=self.root, text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result
