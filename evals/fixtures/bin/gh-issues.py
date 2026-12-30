"""Memória do stub do gh: guarda as issues que a rodada cria, para a releitura bater.

Só responde pelo que a própria rodada criou. No resto sai com 90, e o stub em bash
segue pelo caminho de sempre. O estado final fica legível em .eval-bin/tracker.md,
que é o que os graders leem.
"""
import argparse, fcntl, json, re, subprocess, sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ESTADO, TRACKER = AQUI / "issues.json", AQUI / "tracker.md"
BASE = "https://github.com/acme-sandbox/planejamento/issues"
NAO_E_COMIGO = 90


def numero(texto):
    m = re.search(r"(\d+)$", texto.split("#issuecomment")[0])
    return m.group(1) if m else ""


def ler(caminho):
    return sys.stdin.read() if caminho == "-" else Path(caminho).read_text()


def labels(valores):
    return [x.strip() for v in valores or [] for x in v.split(",") if x.strip()]


def mostrar(dado, jq):
    texto = json.dumps(dado, ensure_ascii=False)
    if jq:
        r = subprocess.run(["jq", "-rc", jq], input=texto, text=True, capture_output=True)
        sys.stderr.write(r.stderr)
        sys.stdout.write(r.stdout)
        return r.returncode
    print(texto)
    return 0


def nova(d, titulo, corpo, etiquetas, pessoas=()):
    n = str(400 + len(d))
    d[n] = {"number": int(n), "title": titulo, "body": corpo, "state": "OPEN", "stateReason": "",
            "labels": [{"name": x} for x in etiquetas], "url": f"{BASE}/{n}", "comments": [],
            "assignees": [{"login": x.replace("@me", "dev")} for x in pessoas]}
    return d[n]


def comentar(d, issue, corpo):
    cid = 9001 + sum(len(i["comments"]) for i in d.values())
    c = {"id": cid, "author": {"login": "dev"}, "body": corpo,
         "url": f"{issue['url']}#issuecomment-{cid}"}
    issue["comments"].append(c)
    return c


def fechar(issue, motivo):
    issue["state"] = "CLOSED"
    issue["stateReason"] = (motivo or "completed").upper().replace(" ", "_")


def rest(x):
    """A API REST usa outros nomes: html_url, user, estado em minúscula."""
    y = {**x, "html_url": x["url"], "user": {"login": "dev"}}
    if "state" in x:
        y.update(state=x["state"].lower(), comments=len(x["comments"]))
    return y


def cmd_issue(d, argv):
    acao = argv[0] if argv else ""
    p = argparse.ArgumentParser(prog="gh issue " + acao, allow_abbrev=False, add_help=False)
    p.add_argument("alvos", nargs="*")
    for f in (["-R", "--repo"], ["-t", "--title"], ["-b", "--body"], ["-F", "--body-file"],
              ["-m", "--milestone"], ["-p", "--project"], ["-q", "--jq"], ["-s", "--state"],
              ["-S", "--search"], ["-L", "--limit"], ["-r", "--reason"], ["--json"], ["--parent"]):
        p.add_argument(*f)
    for f in (["-l", "--label"], ["-a", "--assignee"], ["--add-label"], ["--remove-label"],
              ["--add-assignee"], ["--add-sub-issue"]):
        p.add_argument(*f, action="append")
    p.add_argument("--edit-last", action="store_true")
    if acao == "view":
        p.add_argument("-c", "--comments", action="store_true")
    else:
        p.add_argument("-c", "--comment")
    a, _ = p.parse_known_args(argv[1:])
    corpo = ler(a.body_file) if a.body_file else a.body

    if acao == "create":
        if not a.title or corpo is None:
            print("must provide `--title` and `--body` when not running interactively", file=sys.stderr)
            return 1
        print(nova(d, a.title, corpo, labels(a.label), labels(a.assignee))["url"])
        return 0

    if acao == "list":
        pedidas = labels(a.label)
        if not d or (AQUI / "graph").is_dir() or not any(x.startswith("kdd:") for x in pedidas):
            return NAO_E_COMIGO
        estado = (a.state or "open").upper()
        achadas = [i for i in d.values() if estado in ("ALL", i["state"])
                   and set(pedidas) <= {x["name"] for x in i["labels"]}]
        if a.json:
            return mostrar([{k: i.get(k) for k in a.json.split(",")} for i in achadas], a.jq)
        for i in achadas:
            print(i["number"], i["state"], i["title"], ", ".join(x["name"] for x in i["labels"]), sep="\t")
        return 0

    issues = [d.get(numero(x)) for x in a.alvos]
    if not issues or None in issues:
        return NAO_E_COMIGO
    for i in issues:
        if acao == "view":
            if a.json:
                return mostrar({k: i.get(k) for k in a.json.split(",")}, a.jq)
            if a.comments:  # como o gh sem terminal: só os comentários
                for c in i["comments"]:
                    print(f"author:\tdev\nassociation:\towner\nedited:\tfalse\nstatus:\tnone\n--\n{c['body']}\n--")
                return 0
            nomes = ", ".join(x["name"] for x in i["labels"])
            print(f"title:\t{i['title']}\nstate:\t{i['state']}\nauthor:\tdev\nlabels:\t{nomes}\n"
                  f"comments:\t{len(i['comments'])}\nnumber:\t{i['number']}\n--\n{i['body']}")
        elif acao == "edit":
            i["title"] = a.title or i["title"]
            i["body"] = i["body"] if corpo is None else corpo
            fora = labels(a.remove_label)
            nomes = [x["name"] for x in i["labels"] if x["name"] not in fora]
            nomes += [x for x in labels(a.add_label) if x not in nomes]
            i["labels"] = [{"name": x} for x in nomes]
            i["assignees"] += [{"login": x.replace("@me", "dev")} for x in labels(a.add_assignee)]
            print(i["url"])
        elif acao == "comment":
            if corpo is None:
                print("flags required when not running interactively: --body, --body-file", file=sys.stderr)
                return 1
            if a.edit_last and i["comments"]:
                i["comments"][-1]["body"] = corpo
                print(i["comments"][-1]["url"])
            else:
                print(comentar(d, i, corpo)["url"])
        elif acao == "close":
            if a.comment:
                comentar(d, i, a.comment)
            fechar(i, a.reason)
            print(f"✓ Closed issue #{i['number']} ({i['title']})")
        elif acao == "reopen":
            i.update(state="OPEN", stateReason="REOPENED")
            print(f"✓ Reopened issue #{i['number']} ({i['title']})")
        else:
            return NAO_E_COMIGO
    return 0


def cmd_api(d, argv):
    p = argparse.ArgumentParser(prog="gh api", allow_abbrev=False, add_help=False)
    p.add_argument("rota")
    p.add_argument("-X", "--method")
    p.add_argument("-q", "--jq")
    p.add_argument("--input")
    p.add_argument("-H", "--header", action="append")
    p.add_argument("-f", "--raw-field", action="append", default=[])
    p.add_argument("-F", "--field", action="append", default=[])
    p.add_argument("--paginate", action="store_true")
    a, _ = p.parse_known_args(argv)
    m = re.search(r"/issues(?:/(comments/)?(\d+)(/comments)?)?/?(?:\?.*)?$", a.rota)
    if not m:
        return NAO_E_COMIGO
    campos = json.loads(ler(a.input)) if a.input else {}
    for par, tipado in [(x, False) for x in a.raw_field] + [(x, True) for x in a.field]:
        k, _, v = par.partition("=")
        v = ler(v[1:]) if tipado and v.startswith("@") else v
        if k.endswith("[]"):
            campos.setdefault(k[:-2], []).append(v)
        else:
            campos[k] = v
    metodo = (a.method or ("POST" if campos else "GET")).upper()
    um_comentario, n, comentarios = m.groups()

    if um_comentario:
        c = next((c for i in d.values() for c in i["comments"] if str(c["id"]) == n), None)
        if not c:
            return NAO_E_COMIGO
        if metodo == "PATCH":
            c["body"] = campos.get("body", c["body"])
        return mostrar(rest(c), a.jq)
    if n is None:
        if metodo != "POST":
            return NAO_E_COMIGO
        i = nova(d, campos.get("title", ""), campos.get("body", ""), campos.get("labels", []), campos.get("assignees", []))
        return mostrar(rest(i), a.jq)
    if n not in d:
        return NAO_E_COMIGO
    if comentarios:
        if metodo == "POST":
            return mostrar(rest(comentar(d, d[n], campos.get("body", ""))), a.jq)
        return mostrar([rest(c) for c in d[n]["comments"]], a.jq)
    if metodo == "PATCH":
        d[n].update({k: campos[k] for k in ("title", "body") if k in campos})
        if campos.get("state") == "closed":
            fechar(d[n], campos.get("state_reason"))
    return mostrar(rest(d[n]), a.jq)


def gravar(d):
    ESTADO.write_text(json.dumps(d, ensure_ascii=False, indent=1))
    partes = []
    for i in d.values():
        nomes = ",".join(x["name"] for x in i["labels"])
        partes.append(f"@@ ISSUE #{i['number']} | {i['state']} {i['stateReason']} | {nomes} | {i['title']}\n\n{i['body']}\n")
        partes += [f"@@ COMENTÁRIO em #{i['number']} | {c['url']}\n\n{c['body']}\n" for c in i["comments"]]
    TRACKER.write_text("\n".join(partes))


def main():
    with open(AQUI / "trava", "w") as trava:
        fcntl.flock(trava, fcntl.LOCK_EX)  # o agente pode criar várias em paralelo
        d = json.loads(ESTADO.read_text()) if ESTADO.exists() else {}
        antes = json.dumps(d)
        rc = {"issue": cmd_issue, "api": cmd_api}[sys.argv[1]](d, sys.argv[2:])
        if json.dumps(d) != antes:
            gravar(d)
    return rc


if __name__ == "__main__":
    sys.exit(main())
