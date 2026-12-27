from support import Sandbox

WHEN = "2026-10-13T10:00:00+07:00"


class WorkloadTests(Sandbox):
    def collect(self, *repos, since="2026-10-12", until="2026-10-18", extra=(), code=0):
        args = ["--since", since, "--until", until, *extra]
        for repo in repos:
            args += ["--repo", str(repo)]
        return self.script("workload/scripts/collect_commits.py", *args, code=code).stdout

    def entries(self, output):
        return [line for line in output.splitlines() if line.startswith("- ")]

    def test_identical_subject_and_time_in_two_repos_are_both_kept(self):
        web, api = self.repo("web"), self.repo("api")
        for repo in (web, api):
            # Same subject and time, but other content: identical content would be one and the same commit
            self.commit(repo, "x", repo.name, subject="fix: shared wording", when=WHEN)
        for order in ((web, api), (api, web)):
            with self.subTest(first=order[0].name):
                entries = self.entries(self.collect(*order))
                self.assertEqual(len(entries), 2)
                self.assertEqual({e.split("[")[1].split("]")[0] for e in entries}, {"web", "api"})

    def test_rebased_copy_on_another_branch_counts_once(self):
        app = self.repo()
        self.commit(app, "base", "0", subject="chore: start", when="2026-10-12T09:00:00+07:00")
        self.commit(app, "x", "1", subject="feat: export", when=WHEN)
        self.git(app, "switch", "-qc", "copy", "HEAD~1")
        self.git(app, "cherry-pick", "main", GIT_COMMITTER_DATE="2026-10-14T09:00:00+07:00")
        output = self.collect(app)
        self.assertEqual(sum("feat: export" in e for e in self.entries(output)), 1)
        self.assertIn("1 copies skipped", output)

    def test_same_repo_by_name_path_or_clone_is_read_once(self):
        app = self.repo()
        self.commit(app, "x", "1", subject="feat: once", when=WHEN)
        clone = self.root / "elsewhere" / "app-copy"
        self.git(self.root, "clone", "-q", str(app), str(clone))
        self.git(clone, "config", "user.name", "Test Dev")
        output = self.collect("app", app, clone)
        self.assertEqual(len(self.entries(output)), 1)
        self.assertEqual(sum(line.startswith("# ") for line in output.splitlines()), 2)

    def test_folders_with_one_name_get_their_parent(self):
        (self.root / "work").mkdir()
        (self.root / "home").mkdir()
        first, second = self.repo("work/api"), self.repo("home/api")
        for repo in (first, second):
            self.commit(repo, "x", repo.parent.name, subject="feat: " + repo.parent.name, when=WHEN)
        output = self.collect(first, second)
        self.assertIn("[work/api]", output)
        self.assertIn("[home/api]", output)

    def test_author_is_the_exact_name_or_email(self):
        app = self.repo()
        self.git(app, "config", "user.name", "A.B [dev]")
        name = {"GIT_AUTHOR_NAME": "A.B [dev]"}
        self.commit(app, "1", "1", subject="feat: mine", when=WHEN, **name)
        self.commit(app, "2", "2", subject="feat: other laptop", when=WHEN.replace("10:", "11:"),
                    GIT_AUTHOR_NAME="Another Name", GIT_AUTHOR_EMAIL="DEV@example.invalid")
        self.commit(app, "3", "3", subject="feat: colleague", when=WHEN.replace("10:", "12:"),
                    GIT_AUTHOR_NAME="A.B [dev] Junior", GIT_AUTHOR_EMAIL="junior@example.invalid")
        self.commit(app, "4", "4", subject="feat: regex lookalike", when=WHEN.replace("10:", "13:"),
                    GIT_AUTHOR_NAME="AxB d", GIT_AUTHOR_EMAIL="x@example.invalid")
        subjects = [e.split(" ", 4)[-1].split("  ")[0] for e in self.entries(self.collect(app))]
        self.assertEqual(subjects, ["feat: mine", "feat: other laptop"])
        output = self.collect(app, extra=["--author", "junior@EXAMPLE"])
        self.assertEqual([e.split(" ", 4)[-1].split("  ")[0] for e in self.entries(output)], ["feat: colleague"])

    def test_before_five_is_the_previous_day(self):
        app = self.repo()
        # In time order: git log --since stops walking at the first older commit
        self.commit(app, "c", "3", subject="feat: outside", when="2026-10-12T04:59:00+07:00")
        self.commit(app, "a", "1", subject="feat: late", when="2026-10-14T04:59:00+07:00")
        self.commit(app, "b", "2", subject="feat: early", when="2026-10-14T05:00:00+07:00")
        days = {}
        for line in self.collect(app, since="2026-10-12", until="2026-10-14").splitlines():
            if line.startswith("## "):
                day = line[3:13]
            elif line.startswith("- "):
                days.setdefault(day, []).append(line)
        self.assertEqual(len(days["13/10/2026"]), 1)
        self.assertIn("04:59 late-night", days["13/10/2026"][0])
        self.assertIn("feat: early", days["14/10/2026"][0])
        self.assertNotIn("12/10/2026", days)

    def test_no_identity_is_an_error_not_an_empty_week(self):
        app = self.repo()
        self.commit(app, "a", "1", when=WHEN)
        self.git(app, "config", "--unset", "user.name")
        self.git(app, "config", "--unset", "user.email")
        self.assertEqual(self.entries(self.collect(app, code=1)), [])
