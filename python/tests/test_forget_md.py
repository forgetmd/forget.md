import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent))

from forget_md import load, merge, parse, validate, effective  # noqa: E402
from forget_md.core import duration_hours  # noqa: E402

EX = ROOT / "examples"


def errors(issues):
    return [i for i in issues if i.level == "error"]


class Examples(unittest.TestCase):
    def test_valid_examples_have_no_errors(self):
        for name in ("personal", "organization", "repository"):
            with self.subTest(name=name):
                _, issues = load(str(EX / name / "FORGET.md"))
                self.assertEqual(errors(issues), [], [str(i) for i in issues])

    def test_invalid_example_reports_each_problem(self):
        _, issues = load(str(EX / "invalid" / "FORGET.md"))
        text = "\n".join(str(i) for i in errors(issues))
        for expected in (
            "scope must be one of",
            "'## Never keep' is missing",
            "'## Erase' is missing",
            "'half-life' must be a duration",
            "'min-evidence' must be at least 1",
            "'require-provenance' is fixed",
            "'approval' must be one of",
            "'preferences-widen-scope' is fixed",
        ):
            self.assertIn(expected, text)
        warnings = [str(i) for i in issues if i.level == "warning"]
        self.assertTrue(any("unknown key 'favourite-colour'" in w for w in warnings))

    def test_errors_carry_line_numbers(self):
        _, issues = load(str(EX / "invalid" / "FORGET.md"))
        half = [i for i in issues if "half-life" in i.message][0]
        self.assertEqual(half.line, 10)


class Parsing(unittest.TestCase):
    def doc(self, body, meta="forget-md: 0.1\nscope: personal"):
        return f"---\n{meta}\n---\n{body}"

    def test_comments_are_stripped(self):
        p, _ = parse(self.doc("## Never keep\n- credentials   # no keys\n## Erase\n- deadline: 7d # one week\n"))
        self.assertEqual(p.never_keep, ["credentials"])
        self.assertEqual(p.rules["deadline"], "7d")

    def test_section_names_case_insensitive(self):
        p, issues = parse(self.doc("## NEVER KEEP\n- health\n## erase\n- cascade: true\n"))
        self.assertEqual(errors(issues + validate(p)), [])

    def test_missing_front_matter(self):
        p, issues = parse("## Never keep\n- health\n## Erase\n")
        self.assertTrue(any("front matter" in i.message for i in issues))

    def test_duplicate_key(self):
        p, issues = parse(self.doc("## Never keep\n## Erase\n- deadline: 7d\n- deadline: 8d\n"))
        self.assertTrue(any("set twice" in i.message for i in issues))

    def test_key_in_wrong_section(self):
        p, issues = parse(self.doc("## Never keep\n## Erase\n- half-life: 7d\n"))
        msgs = [i.message for i in validate(p)]
        self.assertTrue(any("belongs in '## Fade'" in m for m in msgs))

    def test_include_recent_cannot_exceed_max(self):
        p, _ = parse(self.doc("## Never keep\n## Erase\n## Retrieve\n- max-items: 2\n- include-recent: 3\n"))
        self.assertTrue(any("cannot exceed" in i.message for i in validate(p)))

    def test_unknown_section_is_warning_not_error(self):
        p, issues = parse(self.doc("## Never keep\n## Erase\n## Wishes\n- be kind\n"))
        all_issues = issues + validate(p)
        self.assertEqual(errors(all_issues), [])
        self.assertTrue(any("unknown section" in i.message for i in all_issues))


class Durations(unittest.TestCase):
    def test_units(self):
        self.assertEqual(duration_hours("2h"), 2)
        self.assertEqual(duration_hours("1d"), 24)
        self.assertEqual(duration_hours("1w"), 168)
        self.assertEqual(duration_hours("1m"), 720)
        self.assertEqual(duration_hours("1y"), 8760)
        self.assertEqual(duration_hours("never"), float("inf"))
        with self.assertRaises(ValueError):
            duration_hours("90 days")


class Defaults(unittest.TestCase):
    def test_traits_of_others_always_implied(self):
        p, _ = parse("---\nforget-md: 0.1\nscope: personal\n---\n## Never keep\n## Erase\n")
        self.assertIn("traits-of-others", effective(p)["never-keep"])

    def test_preference_half_life_follows_half_life(self):
        p, _ = parse("---\nforget-md: 0.1\nscope: personal\n---\n## Never keep\n## Fade\n- half-life: 10d\n## Erase\n")
        self.assertEqual(effective(p)["half-life.preferences"], "10d")


class Merging(unittest.TestCase):
    def test_most_restrictive_wins(self):
        org, _ = load(str(EX / "organization" / "FORGET.md"))
        personal, _ = load(str(EX / "personal" / "FORGET.md"))
        m = merge([org, personal])
        self.assertEqual(m["half-life"], "60d")           # shorter of 60d, 90d
        self.assertEqual(m["deadline"], "7d")             # shorter of 30d, 7d
        self.assertEqual(m["expire-after"], "180d")       # shorter of 180d, 1y
        self.assertEqual(m["min-evidence"], "5")          # larger of 5, 3
        self.assertEqual(m["confidence-floor"], "0.6")    # larger
        self.assertEqual(m["on-request"], "delete")       # delete beats retire
        self.assertEqual(m["show-provenance"], "always")  # always beats on-request
        self.assertIn("health", m["never-keep"])            # union
        self.assertIn("anything my children tell an agent", m["never-keep"])
        # org's 60d half-life implies 60d for preferences, capping personal 180d
        self.assertEqual(m["half-life.preferences"], "60d")

    def test_specific_file_cannot_loosen(self):
        base, _ = parse("---\nforget-md: 0.1\nscope: organization\n---\n## Never keep\n- health\n## Retrieve\n- scope: same-context\n## Erase\n- deadline: 7d\n")
        loose, _ = parse("---\nforget-md: 0.1\nscope: repository\n---\n## Never keep\n## Retrieve\n- scope: any\n## Erase\n- deadline: 1y\n")
        m = merge([base, loose])
        self.assertEqual(m["scope"], "same-context")
        self.assertEqual(m["deadline"], "7d")
        self.assertIn("health", m["never-keep"])

    def test_learn_from_takes_most_specific(self):
        a, _ = parse("---\nforget-md: 0.1\nscope: organization\n---\n## Never keep\n## Crystallize\n- learn-from: statements\n## Erase\n")
        b, _ = parse("---\nforget-md: 0.1\nscope: repository\n---\n## Never keep\n## Crystallize\n- learn-from: outcomes\n## Erase\n")
        self.assertEqual(merge([a, b])["learn-from"], "outcomes")


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "forget_md", *args],
            cwd=str(HERE.parent), capture_output=True, text=True,
        )

    def test_validate_exit_codes(self):
        ok = self.run_cli("validate", str(EX / "personal" / "FORGET.md"))
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = self.run_cli("validate", str(EX / "invalid" / "FORGET.md"))
        self.assertEqual(bad.returncode, 1)
        self.assertIn("INVALID", bad.stdout)

    def test_merge_prints_json(self):
        r = self.run_cli("merge", str(EX / "organization" / "FORGET.md"), str(EX / "personal" / "FORGET.md"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["half-life"], "60d")

    def test_merge_refuses_invalid(self):
        r = self.run_cli("merge", str(EX / "invalid" / "FORGET.md"))
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
