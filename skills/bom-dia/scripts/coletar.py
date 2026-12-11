#!/usr/bin/env python3
"""Coleta, via gh, as interações nos PRs e cards do usuário e os PRs do time em revisão.

Uso: coletar.py [--desde AAAA-MM-DDTHH:MM:SSZ] | coletar.py --marcar <agora da coleta>
Saída: JSON em stdout. Erros vão para stderr com código de saída 1.
"""
import argparse
import json
import os
import subprocess
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

DADOS = Path(os.environ.get("PERRO_DADOS", Path.home() / ".claude" / "perro"))
CONFIG = DADOS / "bom-dia.json"
PADRAO = {"projeto": {"owner": "olist", "numero": None}, "status_revisao": "To Review", "org": "olist"}
# Sem execução anterior, cobre um fim de semana inteiro.
JANELA_INICIAL = timedelta(hours=72)
TRECHO = 220

CAMPOS_COMENTARIOS = "comments(last: 30) { nodes { author { login __typename } createdAt body url } }"
CAMPOS_PR = f"""
  __typename number title url isDraft createdAt updatedAt
  author {{ login }}
  repository {{ nameWithOwner }}
  reviewDecision mergeable
  {CAMPOS_COMENTARIOS}
  reviews(last: 30) {{ nodes {{ author {{ login __typename }} state submittedAt body url
    comments(last: 10) {{ nodes {{ author {{ login __typename }} createdAt body url }} }} }} }}
  reviewRequests(first: 10) {{ nodes {{ requestedReviewer {{ ... on User {{ login }} ... on Team {{ slug }} }} }} }}
  commits(last: 1) {{ nodes {{ commit {{ statusCheckRollup {{ state }} }} }} }}
"""
CAMPOS_ISSUE = f"""
  __typename number title url createdAt updatedAt
  author {{ login }}
  repository {{ nameWithOwner }}
  assignees(first: 10) {{ nodes {{ login }} }}
  {CAMPOS_COMENTARIOS}
"""


def gh_graphql(query, **variaveis):
    cmd = ["gh", "api", "graphql", "-f", f"query={query}"]
    for nome, valor in variaveis.items():
        if valor is None:
            continue
        cmd += ["-F" if isinstance(valor, int) else "-f", f"{nome}={valor}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    return json.loads(r.stdout)["data"]


def normalizar(texto):
    sem_acento = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return " ".join(sem_acento.lower().split())


def data(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")) if iso else None


def trecho(texto):
    texto = " ".join((texto or "").split())
    return texto if len(texto) <= TRECHO else texto[:TRECHO] + "…"


def carregar_config():
    cfg = json.loads(json.dumps(PADRAO))
    if CONFIG.exists():
        salvo = json.loads(CONFIG.read_text())
        cfg.update({k: v for k, v in salvo.items() if k != "projeto"})
        cfg["projeto"].update(salvo.get("projeto", {}))
    return cfg


def salvar_config(cfg):
    DADOS.mkdir(parents=True, exist_ok=True)
    CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")


def buscar(consulta):
    query = f"""query($q: String!, $cursor: String) {{
      search(query: $q, type: ISSUE, first: 50, after: $cursor) {{
        pageInfo {{ hasNextPage endCursor }}
        nodes {{ ... on PullRequest {{ {CAMPOS_PR} }} ... on Issue {{ {CAMPOS_ISSUE} }} }}
      }}
    }}"""
    nos, cursor = [], None
    while True:
        r = gh_graphql(query, q=consulta, cursor=cursor)["search"]
        nos += [n for n in r["nodes"] if n]
        if not r["pageInfo"]["hasNextPage"] or len(nos) >= 200:
            return nos
        cursor = r["pageInfo"]["endCursor"]


def interacoes(no):
    """Comentários e reviews do item, do mais antigo ao mais novo."""
    eventos = []
    for c in no.get("comments", {}).get("nodes", []):
        eventos.append(("comentario", c["author"], c["createdAt"], c["body"], c["url"]))
    for rv in no.get("reviews", {}).get("nodes", []):
        if rv["body"] or rv["state"] in ("APPROVED", "CHANGES_REQUESTED"):
            eventos.append((f"review:{rv['state'].lower()}", rv["author"], rv["submittedAt"], rv["body"], rv["url"]))
        for c in rv.get("comments", {}).get("nodes", []):
            eventos.append(("comentario_no_codigo", c["author"], c["createdAt"], c["body"], c["url"]))
    eventos = [e for e in eventos if e[1] and e[2]]
    return sorted(eventos, key=lambda e: e[2])


def resumo_item(no, eu, desde):
    eventos = interacoes(no)
    minha_ultima = max((data(e[2]) for e in eventos if e[1]["login"] == eu), default=None)
    novas = [
        {"tipo": tipo, "autor": autor["login"], "quando": quando, "trecho": trecho(corpo), "url": url}
        for tipo, autor, quando, corpo, url in eventos
        if autor["login"] != eu and autor["__typename"] != "Bot" and data(quando) > desde
    ]
    item = {
        "tipo": "pr" if no["__typename"] == "PullRequest" else "issue",
        "numero": no["number"],
        "repo": no["repository"]["nameWithOwner"],
        "titulo": no["title"],
        "url": no["url"],
        "autor": (no.get("author") or {}).get("login"),
        "atualizado": no["updatedAt"],
        "interacoes_novas": novas,
        # Novas depois da minha última fala: quem respondeu está esperando por mim.
        "respostas_pendentes": sum(1 for n in novas if not minha_ultima or data(n["quando"]) > minha_ultima),
    }
    if item["tipo"] == "pr":
        rollup = (no["commits"]["nodes"] or [{}])[0].get("commit", {}).get("statusCheckRollup") or {}
        item.update({
            "rascunho": no["isDraft"],
            "decisao": no["reviewDecision"],
            "conflito": no["mergeable"] == "CONFLICTING",
            "ci": rollup.get("state"),
            "revisores_pedidos": [
                r["requestedReviewer"].get("login") or f"time:{r['requestedReviewer'].get('slug')}"
                for r in no["reviewRequests"]["nodes"] if r["requestedReviewer"]
            ],
        })
    return item


def itens_do_projeto(cfg):
    query = """query($owner: String!, $numero: Int!, $cursor: String) {
      organization(login: $owner) { projectV2(number: $numero) { title
        items(first: 100, after: $cursor) { pageInfo { hasNextPage endCursor } nodes {
          status: fieldValueByName(name: "Status") { ... on ProjectV2ItemFieldSingleSelectValue { name } }
          content {
            ... on Issue { __typename number title url state repository { nameWithOwner }
              assignees(first: 10) { nodes { login } }
              closedByPullRequestsReferences(first: 5, includeClosedPrs: false) { nodes { number } } }
            ... on PullRequest { __typename number title url state repository { nameWithOwner } }
          }
        } } } }
    }"""
    alvo = normalizar(cfg["status_revisao"])
    itens, cursor, titulo = [], None, None
    while True:
        p = gh_graphql(query, owner=cfg["projeto"]["owner"], numero=int(cfg["projeto"]["numero"]), cursor=cursor)
        projeto = p["organization"]["projectV2"]
        titulo = projeto["title"]
        pagina = projeto["items"]
        for n in pagina["nodes"]:
            c = n.get("content") or {}
            if c.get("state") == "OPEN" and normalizar((n.get("status") or {}).get("name")) == alvo:
                itens.append(c)
        if not pagina["pageInfo"]["hasNextPage"]:
            return titulo, itens
        cursor = pagina["pageInfo"]["endCursor"]


def prs_em_revisao(cfg, eu):
    titulo, itens = itens_do_projeto(cfg)
    alvos = {}
    for c in itens:
        repo = c["repository"]["nameWithOwner"]
        if c["__typename"] == "PullRequest":
            alvos[(repo, c["number"])] = None
        else:
            for pr in c["closedByPullRequestsReferences"]["nodes"]:
                alvos[(repo, pr["number"])] = {"numero": c["number"], "titulo": c["title"], "url": c["url"]}
    query = f"""query($owner: String!, $nome: String!, $numero: Int!) {{
      repository(owner: $owner, name: $nome) {{ pullRequest(number: $numero) {{ {CAMPOS_PR} state }} }} }}"""
    prs = []
    for (repo, numero), card in alvos.items():
        owner, nome = repo.split("/")
        pr = gh_graphql(query, owner=owner, nome=nome, numero=numero)["repository"]["pullRequest"]
        if not pr or pr["state"] != "OPEN" or pr["author"]["login"] == eu:
            continue
        estados = {}
        for rv in pr["reviews"]["nodes"]:
            if rv["author"] and rv["state"] in ("APPROVED", "CHANGES_REQUESTED"):
                estados[rv["author"]["login"]] = rv["state"]
        prs.append({
            "numero": pr["number"], "repo": repo, "titulo": pr["title"], "url": pr["url"],
            "autor": pr["author"]["login"], "rascunho": pr["isDraft"], "aberto_em": pr["createdAt"],
            "decisao": pr["reviewDecision"], "conflito": pr["mergeable"] == "CONFLICTING",
            "ci": ((pr["commits"]["nodes"] or [{}])[0].get("commit", {}).get("statusCheckRollup") or {}).get("state"),
            "aprovacoes": sorted(l for l, s in estados.items() if s == "APPROVED"),
            "pedem_mudancas": sorted(l for l, s in estados.items() if s == "CHANGES_REQUESTED"),
            "revisores_pedidos": [r["requestedReviewer"].get("login") or f"time:{r['requestedReviewer'].get('slug')}"
                                  for r in pr["reviewRequests"]["nodes"] if r["requestedReviewer"]],
            "eu_ja_revisei": any(rv["author"] and rv["author"]["login"] == eu for rv in pr["reviews"]["nodes"]),
            "card": card,
        })
    return titulo, sorted(prs, key=lambda p: p["aberto_em"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--desde", help="ISO 8601 UTC; padrão: última execução marcada")
    ap.add_argument("--marcar", metavar="ISO", help="só grava ISO (o 'agora' da coleta) como última execução")
    args = ap.parse_args()

    cfg = carregar_config()
    if args.marcar:
        cfg["ultima_execucao"] = data(args.marcar).isoformat().replace("+00:00", "Z")
        salvar_config(cfg)
        print(f"marcado: {cfg['ultima_execucao']}")
        return

    agora = datetime.now(timezone.utc).replace(microsecond=0)
    if args.desde:
        desde = data(args.desde)
    elif cfg.get("ultima_execucao"):
        desde = data(cfg["ultima_execucao"])
    else:
        desde = agora - JANELA_INICIAL

    eu = gh_graphql("query { viewer { login } }")["viewer"]["login"]
    org, dia = cfg["org"], desde.strftime("%Y-%m-%d")

    envolvido = {}
    for no in buscar(f"org:{org} is:open involves:{eu} updated:>={dia}"):
        envolvido[no["url"]] = resumo_item(no, eu, desde)
    pedidos = []
    for no in buscar(f"org:{org} is:open is:pr review-requested:{eu} archived:false"):
        item = resumo_item(no, eu, desde)
        envolvido.pop(item["url"], None)
        pedidos.append(item)

    meus_prs = [i for i in envolvido.values() if i["tipo"] == "pr" and i["autor"] == eu]
    outros = [i for i in envolvido.values() if i not in meus_prs and i["interacoes_novas"]]

    saida = {
        "eu": eu, "agora": agora.isoformat(), "desde": desde.isoformat(),
        "meus_prs": sorted(meus_prs, key=lambda i: i["atualizado"], reverse=True),
        "revisao_pedida_a_mim": pedidos,
        "cards_e_prs_com_interacao": sorted(outros, key=lambda i: i["atualizado"], reverse=True),
        "projeto": None, "time_em_revisao": [], "avisos": [],
    }
    if cfg["projeto"].get("numero"):
        try:
            titulo, prs = prs_em_revisao(cfg, eu)
            saida["projeto"] = {"titulo": titulo, "status": cfg["status_revisao"]}
            saida["time_em_revisao"] = prs
        except RuntimeError as e:
            saida["avisos"].append(f"Project não lido: {str(e).splitlines()[0]}")
    else:
        saida["avisos"].append(f"Project não configurado em {CONFIG} (projeto.numero).")

    json.dump(saida, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        print(f"erro do gh: {e}", file=sys.stderr)
        sys.exit(1)
