"""Catalogs of specs, ADRs and plans, scoped or not, in spec_index.py. Stdlib only: python3 -m unittest."""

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

    def test_foreign_references_are_listed_not_verified(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001", related="SPEC-AUDIT-0003, SPEC-AUHT-0002"))
        self.run_script("rebuild")
        res = self.run_script("check")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("2 reference(s) to another catalog", res.stderr)
        self.assertIn("SPEC-RSCTAE-0001: Related → SPEC-AUHT-0002", res.stderr)

    def test_bare_id_in_scoped_catalog_is_an_error(self) -> None:
        # Meant SPEC-RSCTAE-0002: read as foreign, the supersession would go unchecked.
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001").replace("**Supersedes:** None", "**Supersedes:** SPEC-0002"))
        self.write("SPEC-RSCTAE-0002-b.md", spec("SPEC-RSCTAE-0002"))
        self.run_script("rebuild")
        res = self.run_script("check")
        self.assertEqual(res.returncode, 1)
        self.assertIn("Supersedes names SPEC-0002, which has no scope", res.stdout)

    def test_malformed_ids_are_errors(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001", related="SPEC-rsctae-0002, SPEC-RSCTAE-2"))
        self.run_script("rebuild")
        out = self.run_script("check").stdout
        self.assertIn("Related names 'SPEC-rsctae-0002', which is not a spec id", out)
        self.assertIn("Related names 'SPEC-RSCTAE-2', which is not a spec id", out)

    def test_exclude_uses_the_catalog_form(self) -> None:
        self.write("SPEC-RSCTAE-0001-a.md", spec("SPEC-RSCTAE-0001"))
        self.write("SPEC-RSCTAE-0002-b.md", spec("SPEC-RSCTAE-0002"))
        out = self.run_script("related", "--areas", "reporting", "--exclude", "SPEC-RSCTAE-0001").stdout
        self.assertIn("1 candidate(s)", out)
        self.assertNotIn("SPEC-RSCTAE-0001 ", out)
        self.assertIn("1 candidate(s)", self.run_script("related", "--areas", "reporting", "--exclude", "0001").stdout)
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
            text.replace("\n\n---", "\n**Tracking:** grupo/projeto/sub#42\n\n---"), encoding="utf-8"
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
            "[#42](https://gitlab.example.com/grupo/projeto/sub/-/issues/42)",
            (self.docs / "index.md").read_text(),
        )
        self.assertEqual(self.run_script("--issue-url", url, "check").returncode, 0)
        # Another template reads as drift: the index was built with a different one.
        self.assertIn("out of sync", self.run_script("check").stdout)

    def test_nested_tracking_needs_a_template(self) -> None:
        # With the default links a third segment is a typo: it would render a dead link.
        self.run_script("rebuild")
        self.assertIn("is not the cross-repo form owner/repo#N", self.run_script("check").stdout)

    def test_template_needs_num(self) -> None:
        self.assertNotEqual(self.run_script("--issue-url", "https://x/{repo}", "rebuild").returncode, 0)


class UnscopedCatalog(unittest.TestCase):
    """The form every catalog had before scopes: output must not move."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.docs = Path(self._tmp.name) / "specs"
        self.docs.mkdir()
        text = spec("SPEC-0001", related="SPEC-0002").replace("**Status:** Approved", "**Status:** In delivery")
        (self.docs / "SPEC-0001-a.md").write_text(text.replace("\n\n---", "\n**Tracking:** owner/repo#7\n\n---"), encoding="utf-8")
        (self.docs / "SPEC-0002-b.md").write_text(spec("SPEC-0002", related="SPEC-0001"), encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)

    def test_default_links_and_clean_check(self) -> None:
        self.run_script("--docs", str(self.docs), "rebuild")
        self.assertIn("[#7](https://github.com/owner/repo/issues/7)", (self.docs / "index.md").read_text())
        res = self.run_script("--docs", str(self.docs), "--no-path-check", "check")
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_host_on_either_side_of_the_subcommand(self) -> None:
        self.run_script("--docs", str(self.docs), "--host", "ghe.example.com", "rebuild")
        self.assertIn("(https://ghe.example.com/owner/repo/issues/7)", (self.docs / "index.md").read_text())
        res = self.run_script("check", "--docs", str(self.docs), "--no-path-check", "--host", "ghe.example.com")
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_host_and_issue_url_are_alternatives(self) -> None:
        res = self.run_script("--docs", str(self.docs), "--host", "h", "rebuild", "--issue-url", "https://x/{repo}/{num}")
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("alternatives", res.stderr)

    def test_exclude_accepts_number_and_id(self) -> None:
        for ex in ("SPEC-0001", "0001", "1"):
            out = self.run_script("related", "--docs", str(self.docs), "--areas", "reporting", "--exclude", ex).stdout
            self.assertIn("1 candidate(s)", out, ex)


def adr(sid: str, status: str = "Accepted", spec_ref: str = "SPEC-0042") -> str:
    return (
        f"# {sid} — Locks fenced\n\n**Status:** {status}\n**Date:** 2026-08-04\n"
        f"**Spec:** {spec_ref}\n\n## Context\n\nCorpo.\n"
    )


def plan(sid: str, status: str = "Planned", tracking: str = "owner/repo#7") -> str:
    return (
        f"# {sid} — Cutover\n\n**Date:** 2026-08-04\n**Spec:** SPEC-0042\n"
        f"**Tracking:** {tracking}\n**Status:** {status}\n\n## Rollback\n\nCorpo.\n"
    )


class AdrAndPlanCatalogs(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.docs = self.root / "docs" / "catalogo"
        self.docs.mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, text: str) -> None:
        (self.docs / name).write_text(text, encoding="utf-8")

    def run_script(self, *args: str, docs: bool = True) -> subprocess.CompletedProcess[str]:
        where = ["--docs", str(self.docs)] if docs else []
        return subprocess.run(
            [sys.executable, str(SCRIPT), *where, *args], capture_output=True, text=True, cwd=self.root
        )

    def problems(self, kind: str) -> str:
        """Rebuild, then check: what is left is not index drift."""
        self.run_script("--kind", kind, "rebuild")
        res = self.run_script("--kind", kind, "check")
        self.assertEqual(res.returncode, 1, res.stdout)
        self.assertNotIn("out of sync", res.stdout)
        return res.stdout

    def test_number_index_and_check_with_and_without_scope(self) -> None:
        cases = [
            ("adr", adr, "ADR-", "| ID | Title | Status | Date | Spec |", "Accepted | 2026-08-04 | SPEC-0042 |"),
            ("adr", adr, "ADR-AUTH-", "| ID | Title | Status | Date | Spec |", "Accepted | 2026-08-04 | SPEC-0042 |"),
            ("plan", plan, "PLAN-", "| ID | Title | Status | Date | Spec | Tracking |",
             "Planned | 2026-08-04 | SPEC-0042 | [#7](https://github.com/owner/repo/issues/7) |"),
            ("plan", plan, "PLAN-AUTH-", "| ID | Title | Status | Date | Spec | Tracking |",
             "Planned | 2026-08-04 | SPEC-0042 | [#7](https://github.com/owner/repo/issues/7) |"),
        ]
        for kind, make, prefix, header, row in cases:
            with self.subTest(prefix=prefix):
                for old in self.docs.iterdir():
                    old.unlink()
                self.assertEqual(self.run_script("--kind", kind, "next-id").stdout.strip(), "0001")
                self.write(f"{prefix}0001-a.md", make(f"{prefix}0001"))
                self.write(f"{prefix}0009-b.md", make(f"{prefix}0009"))
                # Highest plus one: the gap stays a gap.
                self.assertEqual(self.run_script("next-id", "--kind", kind).stdout.strip(), "0010")
                self.assertIn("index.md is missing", self.run_script("--kind", kind, "check").stdout)
                self.assertEqual(self.run_script("--kind", kind, "rebuild").returncode, 0)
                index = (self.docs / "index.md").read_text(encoding="utf-8")
                self.assertIn(header, index)
                self.assertIn(f"| [{prefix}0009]({prefix}0009-b.md) | ", index)
                self.assertIn(row, index)
                res = self.run_script("--kind", kind, "check")
                self.assertEqual(res.returncode, 0, res.stdout)
                self.assertEqual(res.stderr, "")

    def test_status_change_without_rebuild_is_drift(self) -> None:
        self.write("PLAN-0001-a.md", plan("PLAN-0001"))
        self.run_script("--kind", "plan", "rebuild")
        self.write("PLAN-0001-a.md", plan("PLAN-0001", status="Completed"))
        res = self.run_script("--kind", "plan", "check")
        self.assertEqual(res.returncode, 1)
        self.assertIn("out of sync with the plans", res.stdout)

    def test_duplicates_and_mixed_forms(self) -> None:
        self.write("ADR-0001-a.md", adr("ADR-0001"))
        self.write("ADR-0001-b.md", adr("ADR-0001"))
        self.assertIn("ADR-0001: duplicate id", self.problems("adr"))
        self.write("ADR-AUTH-0002-c.md", adr("ADR-AUTH-0002"))
        res = self.run_script("--kind", "adr", "next-id")
        self.assertEqual(res.returncode, 2)
        self.assertIn("ADRs use more than one id form", res.stderr)

    def test_fields_and_status_belong_to_the_kind(self) -> None:
        self.write("ADR-0001-a.md", adr("ADR-0001", status="Planned", spec_ref="SPEC-42"))
        out = self.problems("adr")
        self.assertIn("ADR-0001: unknown Status 'Planned'", out)
        self.assertIn("ADR-0001: Spec names 'SPEC-42', which is not a spec id", out)
        for ref in ("42", "spec-0042"):
            self.write("ADR-0001-a.md", adr("ADR-0001", spec_ref=ref))
            self.assertIn(f"ADR-0001: Spec {ref!r} is neither a spec id nor None", self.problems("adr"))
        (self.docs / "ADR-0001-a.md").unlink()
        self.write("PLAN-0001-a.md", plan("PLAN-0001", status="Accepted", tracking="#7"))
        self.write("PLAN-0002-b.md", plan("PLAN-0002").replace("**Spec:** SPEC-0042\n", ""))
        out = self.problems("plan")
        self.assertIn("PLAN-0001: unknown Status 'Accepted'", out)
        self.assertIn("PLAN-0001: Tracking '#7' is not the cross-repo form", out)
        self.assertIn("PLAN-0002: missing required field **Spec:**", out)

    def test_spec_and_tracking_accept_none(self) -> None:
        self.write("PLAN-0001-a.md", plan("PLAN-0001", tracking="None").replace("SPEC-0042", "None"))
        self.run_script("--kind", "plan", "rebuild")
        res = self.run_script("--kind", "plan", "check")
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_superseded_adr_names_an_existing_one(self) -> None:
        self.write("ADR-AUTH-0001-a.md", adr("ADR-AUTH-0001", status="Superseded by ADR-AUTH-0002"))
        self.write("ADR-AUTH-0002-b.md", adr("ADR-AUTH-0002"))
        self.run_script("--kind", "adr", "rebuild")
        res = self.run_script("--kind", "adr", "check")
        self.assertEqual(res.returncode, 0, res.stdout)
        for status, expected in {
            "Superseded": "unknown Status 'Superseded'",
            "Superseded by ADR-AUTH-0009": "Status points at ADR-AUTH-0009, which does not exist",
            "Superseded by ADR-AUTH-0001": "Status points at itself",
            "Superseded by ADR-0002": "Status names ADR-0002, which has no scope",
            "Superseded by ADR-AUTH-2": "Status names 'ADR-AUTH-2', which is not an ADR id",
        }.items():
            with self.subTest(status=status):
                self.write("ADR-AUTH-0001-a.md", adr("ADR-AUTH-0001", status=status))
                out = self.problems("adr")
                self.assertIn(expected, out)
                self.assertIn("1 problem(s) found", out)

    def test_wrong_kind_stops_instead_of_answering_0001(self) -> None:
        self.write("PLAN-0007-a.md", plan("PLAN-0007"))
        self.run_script("--kind", "plan", "rebuild")
        before = (self.docs / "index.md").read_text(encoding="utf-8")
        for args in (["next-id"], ["rebuild"], ["check"], ["--kind", "adr", "next-id"]):
            res = self.run_script(*args)
            self.assertEqual(res.returncode, 2, args)
            self.assertIn("--kind plan", res.stderr)
        self.assertEqual((self.docs / "index.md").read_text(encoding="utf-8"), before)

    def test_dated_plan_is_a_warning(self) -> None:
        self.write("PLAN-0001-a.md", plan("PLAN-0001"))
        self.write("2026-07-28-antigo.md", "# Plano de implementação\n")
        res = self.run_script("--kind", "plan", "next-id")
        self.assertEqual((res.stdout.strip(), res.stderr), ("0002", ""))
        self.run_script("--kind", "plan", "rebuild")
        self.assertNotIn("antigo", (self.docs / "index.md").read_text(encoding="utf-8"))
        res = self.run_script("--kind", "plan", "check")
        self.assertEqual(res.returncode, 0, res.stdout)
        self.assertIn("2026-07-28-antigo.md", res.stderr)
        # Any other name is still a failure: it could be hiding an id.
        self.write("solto.md", "# Solto\n")
        self.assertIn("solto.md: filename must match PLAN-NNNN", self.problems("plan"))

    def test_related_is_for_specs(self) -> None:
        res = self.run_script("--kind", "adr", "related", "--areas", "reporting")
        self.assertEqual(res.returncode, 2)
        self.assertIn("only specs have", res.stderr)

    def test_default_location(self) -> None:
        self.run_script("--kind", "plan", "rebuild", docs=False)
        self.assertIn("# Operational plans", (self.root / "docs/plans/index.md").read_text(encoding="utf-8"))
        res = self.run_script("--kind", "adr", "rebuild", docs=False)
        self.assertEqual(res.returncode, 2)
        self.assertIn("needs --docs", res.stderr)


if __name__ == "__main__":
    unittest.main()
