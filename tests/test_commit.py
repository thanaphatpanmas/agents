from support import Sandbox

# Not a real credential: letters and digits so it looks like one to the scanner
DUMMY = "fixture0value0not0real"


class CommitTests(Sandbox):
    def scan(self, repo, *args, code=0):
        return self.script("commit/scripts/preflight.py", repo, *args, code=code)

    def files(self, repo):
        return set(self.git(repo, "ls-files", "-z").split("\0")) - {""}

    def test_preview_and_retry_never_add_excluded_or_late_files(self):
        repo = self.repo()
        (repo / "app file").write_text("first\n")
        (repo / ".env.local").write_text("example")
        (repo / "excluded.log").touch()
        preview = self.scan(repo).stdout
        self.assertFalse(self.files(repo))
        self.assertIn(".env.local", preview)
        self.assertIn("excluded.log", preview)
        self.scan(repo, "--stage")
        self.assertEqual(self.files(repo), {"app file"})
        # A hook reformatted the staged file and left a new one behind
        (repo / "app file").write_text("formatted\n")
        (repo / "late.txt").touch()
        self.scan(repo, "--restage")
        self.scan(repo, "--staged-only")
        self.assertEqual(self.git(repo, "show", ":app file"), "formatted")
        self.assertEqual(self.files(repo), {"app file"})

    def test_staged_only_checks_index_and_preserves_unstaged_hunks(self):
        repo = self.repo()
        self.commit(repo, "data", "original")
        (repo / "data").write_text("reviewed")
        self.git(repo, "add", "data")
        (repo / "data").write_text("local work")
        (repo / "new").touch()
        tree = self.git(repo, "write-tree")
        self.scan(repo, "--staged-only")
        self.assertEqual(self.git(repo, "write-tree"), tree)
        self.assertEqual((repo / "data").read_text(), "local work")
        self.assertEqual(self.git(repo, "show", ":data"), "reviewed")

    def test_staged_only_reads_the_index_not_the_cleaned_worktree(self):
        repo = self.repo()
        (repo / "config").write_text("api_key=" + DUMMY)
        self.git(repo, "add", "config")
        (repo / "config").write_text("sanitized")
        tree = self.git(repo, "write-tree")
        result = self.scan(repo, "--staged-only", "--include", "config", code=1)
        self.assertIn("config", result.stdout)
        self.assertNotIn(DUMMY, result.stdout + result.stderr)
        self.assertEqual(self.git(repo, "write-tree"), tree)
        # Staging everything takes the cleaned copy, so the value never reaches a commit
        self.scan(repo, "--stage")
        self.assertEqual(self.git(repo, "show", ":config"), "sanitized")

    def test_secret_in_content_is_left_out_until_the_user_clears_it(self):
        repo = self.repo()
        (repo / "settings.py").write_text(f"API_TOKEN = '{DUMMY}'\n")
        (repo / "app.py").write_text("print('ok')\n")
        result = self.scan(repo, "--stage")
        self.assertEqual(self.files(repo), {"app.py"})
        self.assertIn("settings.py  secret: password or token, line 1", result.stdout)
        self.assertNotIn(DUMMY, result.stdout + result.stderr)
        self.scan(repo, "--stage", "--allow-secret", "settings.py")
        self.assertEqual(self.files(repo), {"app.py", "settings.py"})

    def test_nothing_left_once_held_paths_are_out(self):
        repo = self.repo()
        (repo / ".env").write_text("x")
        result = self.scan(repo, "--stage", code=1)
        self.assertIn("nothing left to commit", result.stdout)
        self.assertFalse(self.files(repo))

    def test_review_exceptions_are_literal_and_cannot_override_secrets(self):
        repo = self.repo()
        for name in (".env.example", "test[1].log", "test1.log", ".env", "มีช่อง ว่าง", "-file"):
            (repo / name).touch()
        self.scan(repo, "--stage", "--include", "test[1].log", "--include", ".env")
        self.assertEqual(self.files(repo), {".env.example", "test[1].log", "มีช่อง ว่าง", "-file"})

    def test_deletions_and_untracked_generated_files(self):
        repo = self.repo()
        self.commit(repo, "remove", "old")
        (repo / "remove").unlink()
        (repo / "dist").mkdir()
        (repo / "dist/out").touch()
        (repo / "regular").touch()
        result = self.scan(repo, "--stage")
        self.assertEqual(self.files(repo), {"regular"})
        self.assertIn("D\tremove", self.git(repo, "diff", "--cached", "--name-status", "--no-renames"))
        self.assertIn("dist/  generated: 1 new files", result.stdout)

    def test_deletion_already_staged_survives_every_run(self):
        repo = self.repo()
        self.commit(repo, "old", "1")
        self.git(repo, "rm", "-q", "old")
        (repo / "new").touch()
        self.assertIn("D  old", self.scan(repo).stdout)
        self.scan(repo, "--stage")
        self.scan(repo, "--stage")  # a rerun, as after a cancelled commit
        self.scan(repo, "--restage")
        self.assertEqual(self.files(repo), {"new"})
        self.assertIn("D\told", self.git(repo, "diff", "--cached", "--name-status", "--no-renames"))

    def test_tracked_generated_folder_stays_in(self):
        repo = self.repo()
        self.commit(repo, "dist/keep.js", "old")
        (repo / "dist/keep.js").write_text("new")
        (repo / "dist/added.js").write_text("added")
        self.scan(repo, "--stage")
        self.assertEqual(self.files(repo), {"dist/keep.js", "dist/added.js"})

    def test_large_file_is_held_before_it_is_hashed(self):
        repo = self.repo()
        with open(repo / "huge.bin", "wb") as file:
            file.truncate(6 * 1024 * 1024)
        (repo / "small").touch()
        objects = len(list((repo / ".git/objects").rglob("*")))
        result = self.scan(repo, "--stage")
        self.assertIn("huge.bin  large: 6.0 MB", result.stdout)
        self.assertEqual(self.files(repo), {"small"})
        self.assertLess(len(list((repo / ".git/objects").rglob("*"))) - objects, 4)

    def test_partly_staged_index_is_reported(self):
        repo = self.repo()
        self.commit(repo, "a", "1")
        self.commit(repo, "b", "1")
        (repo / "a").write_text("2")
        (repo / "b").write_text("2")
        self.git(repo, "add", "a")
        self.assertIn("partly staged", self.scan(repo).stdout)

    def test_stops_on_detached_head_clean_tree_and_merge(self):
        repo = self.repo()
        sha = self.commit(repo, "a", "1")
        self.assertIn("working tree is clean", self.scan(repo, code=1).stdout)
        self.git(repo, "switch", "-q", "--detach", sha)
        (repo / "a").write_text("2")
        self.assertIn("detached", self.scan(repo, code=1).stdout)
        self.git(repo, "switch", "-q", "main")
        (repo / ".git/MERGE_HEAD").write_text(sha + "\n")
        self.assertIn("merge is in progress", self.scan(repo, code=1).stdout)
