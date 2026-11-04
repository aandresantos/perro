"""Hook PreToolUse (Edit, Write, MultiEdit, NotebookEdit): "julgar antes de executar".

Se a branch é de uma task com documento em .harness/tasks/ e a seção Decisões ainda está
pendente, a primeira edição de código da sessão pede confirmação ao usuário. Depois de
uma confirmação na sessão, não pergunta de novo, para não atrapalhar ajustes pequenos.
Sem documento de task, não interfere.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import (  # noqa: E402
    campo_topo, dir_dados, eh_codigo, ler_evento, pendente, responder, secoes, task_atual,
)

ORIGEM = "editar-sem-decisao"


def ja_perguntou(sessao):
    caminho = os.path.join(dir_dados(), "hooks.jsonl")
    if not sessao or not os.path.exists(caminho):
        return False
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except ValueError:
                continue
            if d.get("sessao") == sessao and d.get("hook") == ORIGEM:
                return True
    return False


def main():
    evento = ler_evento()
    entrada = evento.get("tool_input") or {}
    arquivo = entrada.get("file_path") or entrada.get("notebook_path")
    if not eh_codigo(arquivo):
        return
    task = task_atual(evento.get("cwd") or os.getcwd())
    if not task:
        return
    ident, caminho, raiz = task
    alvo = os.path.abspath(os.path.join(raiz, arquivo))
    if not os.path.exists(caminho) or not alvo.startswith(os.path.abspath(raiz) + os.sep):
        return
    texto = open(caminho, encoding="utf-8").read()
    if not pendente(secoes(texto).get("Decisões")) or ja_perguntou(evento.get("session_id")):
        return
    fase = campo_topo(texto, "Fase atual") or "desconhecida"
    responder([], [
        f"a task {ident} ainda não tem Decisões aprovadas (fase {fase}). "
        "Aprove só se esta edição já foi combinada; senão, rode /analise e registre a decisão antes. "
        "Nesta sessão não pergunto de novo."
    ], ORIGEM, evento)


if __name__ == "__main__":
    main()
