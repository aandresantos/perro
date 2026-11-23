"""Roda os casos de hooks/testes/casos.json contra os hooks e compara a decisão.

Uso: python3 hooks/testes/rodar.py

Cada caso informa o hook e uma das entradas:
  - "comando": vira um evento PreToolUse do Bash;
  - "evento": evento completo (ex. Read, Stop, SessionEnd). Com "transcript", o histórico
    simulado é gravado num arquivo temporário e o caminho vai em transcript_path.

"transcript" usa uma notação curta, expandida para o JSONL real do Claude Code:
  ["user", "texto"]             mensagem do usuário
  ["edit", "src/a.php"]         Edit em um arquivo
  ["bash", "comando", erro?]    Bash + resultado (erro=true marca is_error)
  ["agent", "tipo"]             chamada de subagente (ex. "perro:verificador")
  ["cwd", "/caminho"]           cwd gravado nas mensagens seguintes do assistente

"arquivos" ({caminho relativo: conteúdo}) cria arquivos no repositório simulado (a raiz vai em
PERRO_HOOK_RAIZ; "{raiz}" no caso vira esse caminho); "git": true roda git init nele e "git_add" ([caminhos]) os versiona com add -f; "env" acrescenta variáveis de ambiente ao hook; "hooks_previos" pré-preenche hooks.jsonl (ex. pergunta já feita na sessão).

Decisões: "allow" (o hook não decide nada), "ask", "deny", "block" (Stop) ou "contexto"
(SessionStart devolveu additionalContext; o texto é conferido por "motivo_contem").
"metricas_esperadas" confere campos da linha gravada em sessoes.jsonl.
"""

import json
import os
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USO = {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 100, "cache_creation_input_tokens": 20}


def expandir(transcript):
    linhas, n, cwd = [], 0, None

    def assistente(bloco):
        nonlocal n
        n += 1
        linha = {
            "type": "assistant", "timestamp": f"2026-11-04T12:{n:02d}:00Z", "gitBranch": "fin-23700/teste",
            "message": {"id": f"msg_{n}", "role": "assistant", "content": [bloco], "usage": USO},
        }
        if cwd:
            linha["cwd"] = cwd
        return linha

    for item in transcript:
        tipo = item[0]
        if tipo == "cwd":
            cwd = item[1]
        elif tipo == "user":
            linhas.append({"type": "user", "timestamp": "2026-11-04T12:00:00Z",
                           "message": {"role": "user", "content": item[1]}})
        elif tipo == "edit":
            linhas.append(assistente({"type": "tool_use", "id": f"t{len(linhas)}", "name": "Edit",
                                      "input": {"file_path": item[1]}}))
        elif tipo == "agent":
            linhas.append(assistente({"type": "tool_use", "id": f"t{len(linhas)}", "name": "Agent",
                                      "input": {"subagent_type": item[1], "prompt": "verificar"}}))
        elif tipo == "bash":
            ident = f"t{len(linhas)}"
            linhas.append(assistente({"type": "tool_use", "id": ident, "name": "Bash",
                                      "input": {"command": item[1]}}))
            linhas.append({"type": "user", "message": {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": ident, "is_error": bool(item[2:] and item[2])}]}})
    return "\n".join(json.dumps(linha) for linha in linhas) + "\n"


def montar_evento(caso, tmp):
    if "comando" in caso:
        evento = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": caso["comando"]}}
    else:
        evento = dict(caso["evento"])
    evento.setdefault("cwd", "/tmp/repo")
    evento.setdefault("session_id", "sessao-teste")
    if "transcript" in caso:
        caminho = os.path.join(tmp, "transcript.jsonl")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(expandir(caso["transcript"]))
        evento["transcript_path"] = caminho
    return evento


def executar(caso):
    # Caminhos em /tmp contam como temporários nos hooks; casos com git precisam de outro lugar.
    base = os.path.expanduser("~/.cache") if caso.get("git") else None
    if base:
        os.makedirs(base, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base, prefix="perro-teste-") as tmp:
        repo = os.path.join(tmp, "repo")
        caso = json.loads(json.dumps(caso).replace("{raiz}", json.dumps(repo)[1:-1]))
        if caso.get("git"):
            os.makedirs(repo, exist_ok=True)
            subprocess.run(["git", "init", "-q", repo], check=True)
        for relativo, conteudo in caso.get("arquivos", {}).items():
            os.makedirs(os.path.dirname(os.path.join(repo, relativo)), exist_ok=True)
            with open(os.path.join(repo, relativo), "w", encoding="utf-8") as f:
                f.write(conteudo)
        if caso.get("git_add"):
            subprocess.run(["git", "-C", repo, "add", "-f", *caso["git_add"]], check=True)
        if caso.get("hooks_previos"):
            with open(os.path.join(tmp, "hooks.jsonl"), "w", encoding="utf-8") as f:
                f.write("".join(json.dumps(h) + "\n" for h in caso["hooks_previos"]))
        env = dict(os.environ, PERRO_HOOK_BRANCH=caso.get("branch", "fin-23700/teste"),
                   PERRO_DADOS=tmp, PERRO_HOOK_RAIZ=repo)
        env.update(caso.get("env", {}))
        saida = subprocess.run(
            [sys.executable, os.path.join(RAIZ, f"{caso['hook']}.py")],
            input=json.dumps(montar_evento(caso, tmp)), capture_output=True, text=True, env=env, timeout=10,
        )
        metricas = None
        arquivo = os.path.join(tmp, "sessoes.jsonl")
        if os.path.exists(arquivo):
            metricas = json.loads(open(arquivo, encoding="utf-8").read().splitlines()[-1])
    if saida.returncode != 0:
        return "erro", saida.stderr.strip(), metricas
    if not saida.stdout.strip():
        return "allow", "", metricas
    resposta = json.loads(saida.stdout)
    if "hookSpecificOutput" in resposta:
        especifico = resposta["hookSpecificOutput"]
        if "additionalContext" in especifico:
            return "contexto", especifico["additionalContext"], metricas
        return especifico["permissionDecision"], especifico["permissionDecisionReason"], metricas
    return resposta.get("decision"), resposta.get("reason", ""), metricas


def conferir_metricas(esperadas, metricas):
    if not esperadas:
        return []
    if metricas is None:
        return ["nenhuma linha gravada em sessoes.jsonl"]
    return [f"{k}: esperado {v!r}, veio {metricas.get(k)!r}" for k, v in esperadas.items() if metricas.get(k) != v]


def main():
    casos = json.load(open(os.path.join(RAIZ, "testes", "casos.json"), encoding="utf-8"))
    falhas = 0
    for caso in casos:
        decisao, motivo, metricas = executar(caso)
        problemas = []
        if decisao != caso["esperado"]:
            problemas.append(f"esperado {caso['esperado']}, veio {decisao}: {motivo}")
        elif caso.get("motivo_contem", "") not in motivo:
            problemas.append(f"motivo sem \"{caso['motivo_contem']}\": {motivo}")
        problemas += conferir_metricas(caso.get("metricas_esperadas"), metricas)
        falhas += bool(problemas)
        print(f"{'FALHA' if problemas else 'ok  '} {caso['hook']}: {caso['descricao']}")
        for p in problemas:
            print(f"      {p}")
    print(f"\n{len(casos) - falhas}/{len(casos)} casos passaram")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
