"""Scoped catalogs (SPEC-<SCOPE>-NNNN) in spec_index.py. Stdlib only: python3 -m unittest."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/dispatch/scripts/spec_index.py"


def spec(sid: str, title: str = "Painel", related: str = "None", components: str = "api") -> str:
    return (
        f"# {sid} — {title}\n\n"
        "**Status:** Approved\n**Date:** 2026-07-28\n**Areas:** reporting\n"
        f"**Components:** {components}\n**Related:** {related}\n**Supersedes:** None\n\n---\n\nCorpo.\n"
    )


class ScopedCatalog(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.docs = Path(self._tmp.name) / "specs"
        self.docs.mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> None:
        (self.docs / name).write_text(text, encoding="utf-8")

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--docs", str(self.docs), "--no-path-check", *args],
            capture_output=True,
            text=True,
        )

    def test_empty_catalog_takes_scope_from_flag(self) -> None:
        self.assertEqual(self.run_script("next-id", "--scope", "RSCTAE").stdout.strip(), "0001")

    def test_scope_is_read_from_filenames(self) -> None:
        self.write("SPEC-RSCTAE-0001-painel.md", spec("SPEC-RSCTAE-0001"))
        self.assertEqual(self.run_script("next-id").stdout.strip(), "0002")
        self.assertEqual(self.run_script("rebuild").returncode, 0)
        self.assertIn("[SPEC-RSCTAE-0001](SPEC-RSCTAE-0001-painel.md)", (self.docs / "index.md").read_text())
        res = self.run_script("check")
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_mixed_forms_stop_every_subcommand(self) -> None:
        self.write("SPEC-RSCTAE-0001-painel.md", spec("SPEC-RSCTAE-0001"))
        self.write("SPEC-0002-outra.md", spec("SPEC-0002"))
        for cmd in (["next-id"], ["rebuild"], ["check"], ["related", "--areas", "reporting"]):
            res = self.run_script(*cmd)
            self.assertEqual(res.returncode, 2, cmd)
            self.assertIn("more than one id form", res.stderr)

    def test_flag_disagreeing_with_catalog_is_an_error(self) -> None:
        self.write("SPEC-RSCTAE-0001-painel.md", spec("SPEC-RSCTAE-0001"))
        res = self.run_script("related", "--scope", "AUDIT", "--areas", "reporting")
        self.assertEqual(res.returncode, 2)
        self.assertIn("disagrees", res.stderr)

    def test_bad_scope_is_rejected(self) -> None:
        self.assertNotEqual(self.run_script("next-id", "--scope", "rsc-tae").returncode, 0)

    def test_title_must_carry_the_scope(self) -> None:
        self.write("SPEC-RSCTAE-0001-painel.md", spec("SPEC-0001"))
        res = self.run_script("check")
        self.assertEqual(res.returncode, 1)
        self.assertIn("SPEC-RSCTAE-NNNN", res.stdout)

    def test_duplicate_ids(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001"))
        self.write("SPEC-RSCTAE-0001-b.md", spec("SPEC-RSCTAE-0001"))
        self.run_script("rebuild")
        self.assertIn("SPEC-RSCTAE-0001: duplicate id", self.run_script("check").stdout)

    def test_related_reciprocity_inside_the_catalog(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001", related="SPEC-RSCTAE-0002"))
        self.write("SPEC-RSCTAE-0002-b.md", spec("SPEC-RSCTAE-0002"))
        self.run_script("rebuild")
        out = self.run_script("check").stdout
        self.assertIn("SPEC-RSCTAE-0001: Related names SPEC-RSCTAE-0002, which does not name it back", out)

    def test_foreign_references_are_counted_not_verified(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001", related="SPEC-AUDIT-0003, SPEC-0007"))
        self.run_script("rebuild")
        res = self.run_script("check")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("2 reference(s) to another catalog", res.stderr)

    def test_exclude_uses_the_catalog_form(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001"))
        self.write("SPEC-RSCTAE-0002-b.md", spec("SPEC-RSCTAE-0002"))
        out = self.run_script("related", "--areas", "reporting", "--exclude", "SPEC-RSCTAE-0001").stdout
        self.assertIn("1 candidate(s)", out)
        self.assertNotIn("SPEC-RSCTAE-0001 ", out)
        res = self.run_script("related", "--areas", "reporting", "--exclude", "SPEC-0001")
        self.assertEqual(res.returncode, 2)
        self.assertIn("--exclude", res.stderr)


class IssueLinks(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.docs = Path(self._tmp.name) / "specs"
        self.docs.mkdir()
        text = spec("SPEC-0001").replace("**Status:** Approved", "**Status:** In delivery")
        (self.docs / "SPEC-0001-painel.md").write_text(
            text.replace("\n\n---", "\n**Tracking:** cosinf/suap/sub#42\n\n---"), encoding="utf-8"
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--docs", str(self.docs), "--no-path-check", *args],
            capture_output=True,
            text=True,
        )

    def test_template_renders_nested_group(self) -> None:
        url = "https://gitlab.example.com/{repo}/-/issues/{num}"
        self.run_script("--issue-url", url, "rebuild")
        self.assertIn(
            "[#42](https://gitlab.example.com/cosinf/suap/sub/-/issues/42)",
            (self.docs / "index.md").read_text(),
        )
        self.assertEqual(self.run_script("--issue-url", url, "check").returncode, 0)
        # Another template reads as drift: the index was built with a different one.
        self.assertIn("out of sync", self.run_script("check").stdout)

    def test_template_needs_num(self) -> None:
        self.assertNotEqual(self.run_script("--issue-url", "https://x/{repo}", "rebuild").returncode, 0)


if __name__ == "__main__":
    unittest.main()
