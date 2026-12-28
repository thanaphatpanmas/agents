import re
import unittest

from support import SKILLS

NAMES = ("commit", "pr", "screenshot", "story", "workload")


class SharedTests(unittest.TestCase):
    def test_find_repo_copies_are_identical(self):
        copies = {name: (SKILLS / name / "scripts/find_repo.py").read_bytes() for name in ("commit", "pr", "workload")}
        self.assertEqual(len(set(copies.values())), 1, "edit all three find_repo.py copies together")

    def test_frontmatter_and_every_file_a_skill_names_exists(self):
        for name in NAMES:
            with self.subTest(skill=name):
                text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
                front = text.split("---")[1]
                self.assertIn(f"\nname: {name}\n", front)
                description = re.search(r"\ndescription: (?:>-\n)?(.+?)\n(?=\S+:)", front, re.S).group(1)
                self.assertLessEqual(len(" ".join(description.split())), 1024)
                for path in set(re.findall(r"(?:scripts|references)/[\w.-]+\.(?:py|js|md)", text)):
                    self.assertTrue((SKILLS / name / path).is_file(), path)
