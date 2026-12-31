"""A versão do plugin mora num arquivo só e sobe num PR só dela.

Quando todo PR subia a versão, dois PRs abertos ao mesmo tempo editavam a mesma linha e o
segundo sempre conflitava. O teste compara o branch com a main; sem dependências:
python3 -m unittest discover -s tests
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ".claude-plugin/plugin.json"
MARKETPLACE = ".claude-plugin/marketplace.json"


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stdout}{r.stderr}")
    return r.stdout.strip()


def parse(version: str) -> tuple[int, ...]:
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError(f"versão fora do formato X.Y.Z: {version!r}")
    return tuple(int(n) for n in version.split("."))


def version_problem(repo: Path, base: str) -> str | None:
    """O que há de errado com a versão no branch atual em relação a `base`, ou None."""
    fork = git(repo, "merge-base", base, "HEAD")
    before = json.loads(git(repo, "show", f"{fork}:{PLUGIN}"))["version"]
    after = json.loads((repo / PLUGIN).read_text(encoding="utf-8"))["version"]
    if after == before:
        return None
    if parse(after) <= parse(before):
        return f"a versão foi de {before} para {after}; um release só sobe"
    others = sorted(set(git(repo, "diff", "--name-only", fork).splitlines()) - {PLUGIN})
    if others:
        return (
            f"a versão foi de {before} para {after} junto com outras mudanças ({', '.join(others)}). "
            f"Volte a versão para {before}: ela sobe num PR de release, que só altera {PLUGIN}"
        )
    return None


class ThisRepository(unittest.TestCase):
    def test_version_lives_only_in_plugin_json(self) -> None:
        parse(json.loads((ROOT / PLUGIN).read_text(encoding="utf-8"))["version"])
        for entry in json.loads((ROOT / MARKETPLACE).read_text(encoding="utf-8"))["plugins"]:
            self.assertNotIn("version", entry, f"tire a versão de {MARKETPLACE}: vale a de {PLUGIN}")

    def test_version_only_changes_in_a_release(self) -> None:
        try:
            git(ROOT, "rev-parse", "--verify", "origin/main")
        except (RuntimeError, OSError):
            if os.environ.get("CI"):
                raise
            self.skipTest("sem origin/main para comparar")
        problem = version_problem(ROOT, "origin/main")
        self.assertIsNone(problem, problem)


class VersionRule(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        git(self.repo, "init", "-q", "-b", "main")
        for key, value in {"user.name": "t", "user.email": "t@example.com", "commit.gpgsign": "false"}.items():
            git(self.repo, "config", key, value)
        self.commit(version="0.6.0", skill="base\n")

    def commit(self, version: str | None = None, **files: str) -> None:
        if version:
            (self.repo / PLUGIN).parent.mkdir(exist_ok=True)
            (self.repo / PLUGIN).write_text(json.dumps({"name": "kdd", "version": version}, indent=2))
        for name, text in files.items():
            (self.repo / name).write_text(text)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-q", "-m", "x")

    def branch(self, name: str) -> None:
        git(self.repo, "switch", "-q", "-c", name, "main")

    def test_change_without_bump_passes(self) -> None:
        self.branch("feat")
        self.commit(skill="nova\n")
        self.assertIsNone(version_problem(self.repo, "main"))

    def test_bump_alone_passes(self) -> None:
        self.branch("release")
        self.commit(version="0.10.0")
        self.assertIsNone(version_problem(self.repo, "main"))

    def test_bump_with_other_changes_fails(self) -> None:
        self.branch("feat")
        self.commit(version="0.7.0", skill="nova\n")
        self.assertIn("skill", version_problem(self.repo, "main") or "")

    def test_lower_version_fails(self) -> None:
        self.branch("release")
        self.commit(version="0.5.9")
        self.assertIn("só sobe", version_problem(self.repo, "main") or "")

    def test_branch_behind_a_release_passes(self) -> None:
        self.branch("feat")
        self.commit(skill="nova\n")
        git(self.repo, "switch", "-q", "main")
        self.commit(version="0.7.0")
        git(self.repo, "switch", "-q", "feat")
        self.assertIsNone(version_problem(self.repo, "main"))

    def test_parallel_changes_and_a_release_merge_cleanly(self) -> None:
        self.branch("a")
        self.commit(a="a\n")
        self.branch("b")
        self.commit(b="b\n")
        self.branch("release")
        self.commit(version="0.7.0")
        git(self.repo, "switch", "-q", "main")
        for name in ("a", "release", "b"):
            git(self.repo, "merge", "-q", "--no-ff", "--no-edit", name)
        self.assertEqual(json.loads((self.repo / PLUGIN).read_text())["version"], "0.7.0")


if __name__ == "__main__":
    unittest.main()
