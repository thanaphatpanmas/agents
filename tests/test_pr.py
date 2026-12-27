import contextlib
import io
import json
import sys
from unittest.mock import patch

from support import SKILLS, Sandbox

sys.path.insert(0, str(SKILLS / "pr/scripts"))
import pr_context as pr


class PullRequestTests(Sandbox):
    def setUp(self):
        super().setUp()
        self.app = self.repo()
        self.base = self.commit(self.app, "readme", "base")
        self.git(self.app, "remote", "add", "origin", "https://github.com/example/fixture.git")
        self.remote("main", self.base)
        self.git(self.app, "switch", "-qc", "topic")
        self.head = self.commit(self.app, "change", "done")

    def remote(self, branch, sha):
        self.git(self.app, "update-ref", "refs/remotes/origin/" + branch, sha)

    def context(self, *args):
        output = io.StringIO()
        with patch.object(sys, "argv", ["pr_context.py", str(self.app), *args]), \
                patch.object(pr, "cli_status", return_value={"installed": False, "authenticated": False}), \
                contextlib.redirect_stdout(output):
            pr.main()
        return json.loads(output.getvalue())

    def test_explicit_base_skips_ranking(self):
        for n in range(6):
            self.remote(f"feature-{n}", self.base)
        with patch.object(pr, "ahead_behind", wraps=pr.ahead_behind) as counts:
            result = self.context("--base", "main")
        self.assertEqual(result["base"]["suggested"], "main")
        self.assertEqual(counts.call_count, 1)

    def test_tied_stacked_bases_require_confirmation(self):
        for name in ("feature/a", "feature/b"):
            self.remote(name, self.head)
        self.commit(self.app, "more", "new commit")
        result = self.context()
        self.assertTrue(result["base"]["ambiguous"])
        self.assertTrue(result["base"]["suggested"].startswith("feature/"))

    def test_status_failure_cannot_be_reported_as_clean(self):
        git = pr.git

        def failing(repo, command, *args, **kwargs):
            if command == "status":
                return None
            return git(repo, command, *args, **kwargs)

        with patch.object(pr, "git", side_effect=failing), self.assertRaises(SystemExit):
            self.context("--base", "main")

    def test_detects_dirty_worktree_and_same_named_remote_not_upstream(self):
        self.git(self.app, "branch", "-u", "origin/main")
        self.remote("topic", self.head)
        (self.app / "extra").touch()
        info = self.context("--base", "main")
        self.assertEqual(info["uncommitted_files"], 1)
        self.assertFalse(info["push"]["tracks_remote_branch"])
        self.assertEqual(info["push"]["unpushed"], 0)
        self.assertEqual(info["head_oid"], self.head)
        self.assertEqual(info["base"]["oid"], self.base)

    def test_missing_and_self_base_are_rejected(self):
        self.remote("topic", self.head)
        for base in ("missing", "topic", "main~1"):
            with self.subTest(base=base), self.assertRaises(SystemExit):
                self.context("--base", base)

    def test_both_counting_paths_find_the_last_branch(self):
        for branch in ("a", "b", "c", "d", "e", "f", "g"):
            self.remote(branch, self.base)
        self.remote("z-parent", self.head)
        self.commit(self.app, "more", "new commit")
        results = []
        for one_pass in (True, False):
            with self.subTest(one_pass=one_pass), patch.object(pr, "counts_in_one_pass", return_value=one_pass):
                results.append(self.context()["base"])
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0]["suggested"], "z-parent")
        self.assertFalse(results[0]["ambiguous"])
        self.assertEqual(len(results[0]["candidates"]), 5)
        self.assertIn("the fewest of 9 remote branches", results[0]["reason"])

    def test_cut_from_dev_ahead_of_main_and_promotion(self):
        self.git(self.app, "switch", "-q", "main")
        dev = self.commit(self.app, "dev-only", "dev work")
        self.remote("dev", dev)
        self.git(self.app, "switch", "-qc", "feature", dev)
        self.commit(self.app, "feature", "feature work")
        base = self.context()["base"]
        self.assertEqual((base["suggested"], base["ambiguous"]), ("dev", False))
        self.remote("merged-feature", self.head)
        self.git(self.app, "switch", "-q", "--track", "-C", "dev", "origin/dev")
        self.commit(self.app, "promote", "release prep")
        base = self.context()["base"]
        self.assertEqual((base["suggested"], base["ambiguous"]), ("main", True))
        self.assertEqual([c["branch"] for c in base["candidates"]], ["main"])

    def test_templates_found_without_listing_every_file(self):
        for path in (".github/PULL_REQUEST_TEMPLATE.md", ".gitlab/merge_request_templates/Bug.md",
                     ".github/pull_request_template/deep/skip.md", "docs/other.md"):
            self.commit(self.app, path, "x", subject="docs: add " + path)
        self.assertEqual(self.context("--base", "main")["templates"],
                         [".github/PULL_REQUEST_TEMPLATE.md", ".gitlab/merge_request_templates/Bug.md"])
