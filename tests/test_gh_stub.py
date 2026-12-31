"""O stub do gh das avaliações devolve na releitura o que a rodada gravou."""
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

BIN = Path(__file__).resolve().parents[1] / "evals" / "fixtures" / "bin"


class GhStub(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        shutil.copytree(BIN, self.dir / ".eval-bin")

    def gh(self, *args, entrada=None):
        r = subprocess.run([".eval-bin/gh", *args], cwd=self.dir, input=entrada, text=True,
                           capture_output=True, env={**os.environ, "GH_LOG": str(self.dir / "gh.log")})
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout.strip()

    def criar(self, titulo, corpo, label):
        return self.gh("issue", "create", "-R", "o/r", "--title", titulo, "--body-file", "-",
                       "--label", f"{label},Backend", "--assignee", "@me", entrada=corpo)

    def test_ciclo_de_uma_issue(self):
        self.assertTrue(self.criar("Entrega", "corpo", "kdd:tracking").endswith("/400"))
        self.assertTrue(self.criar("Tarefa", "usa `x`", "kdd:delivery").endswith("/401"))

        url = self.gh("issue", "comment", "401", "-R", "o/r", "--body", "técnica")
        cid = url.split("#issuecomment-")[1]
        lido = json.loads(self.gh("api", f"repos/o/r/issues/comments/{cid}"))
        self.assertEqual((lido["body"], lido["html_url"]), ("técnica", url))

        self.gh("issue", "edit", "401", "--body", f"Plan: {url}")
        self.gh("issue", "close", "401", "--comment", "feito em abc1234")
        vista = json.loads(self.gh("issue", "view", "401", "--json", "body,state,comments,assignees"))
        self.assertEqual((vista["body"], vista["state"], len(vista["comments"])), (f"Plan: {url}", "CLOSED", 2))

        self.assertEqual(vista["assignees"], [{"login": "dev"}])
        listar = ("issue", "list", "--label", "kdd:delivery", "--json", "number", "--jq", ".[].number")
        self.assertEqual(self.gh(*listar), "")
        self.assertEqual(self.gh(*listar, "--state", "all"), "401")
        self.assertIn("@@ ISSUE #401 | CLOSED COMPLETED | kdd:delivery,Backend | Tarefa",
                      (self.dir / ".eval-bin" / "tracker.md").read_text())

    def test_o_que_a_rodada_nao_criou_segue_como_antes(self):
        self.assertEqual(json.loads(self.gh("issue", "view", "312"))["number"], 312)
        self.assertEqual(self.gh("issue", "list", "-R", "o/planejamento", "--label", "kdd:tracking",
                                 "--json", "number"), "[]")
        self.assertIn("Censo 2026", self.gh("api", "repos/o/r/milestones"))


if __name__ == "__main__":
    unittest.main()
