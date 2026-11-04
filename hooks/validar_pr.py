"""Hook PreToolUse (Bash): padrão do PR do time em `gh pr create` e `gh pr edit`.

Nega: create sem --title (ou com --fill), título sem o prefixo "[Financeiro] ",
título com emoji ou tipo (feat:, fix:...), create sem a label Financeiro.
Pergunta: todo create/edit válido. Draft é permitido (a skill pr cria em draft de propósito).
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import extrair_heredocs, ler_evento, responder, segmentos, sem_prefixos  # noqa: E402

PREFIXO = "[Financeiro] "
LABEL_OBRIGATORIA = "Financeiro"
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF☀-➿⬀-⯿]")
TIPO_RE = re.compile(r"^(feat|fix|chore|refactor|docs|test|style|perf|ci|build)(\(.*?\))?!?:", re.I)


def opcoes(args):
    titulo, labels, fill = None, [], False
    i = 0
    while i < len(args):
        a = args[i]
        prox = args[i + 1] if i + 1 < len(args) else ""
        if a in ("-t", "--title"):
            titulo, i = prox, i + 1
        elif a.startswith("--title="):
            titulo = a.split("=", 1)[1]
        elif a in ("-l", "--label", "--add-label"):
            labels += prox.split(",")
            i += 1
        elif a.startswith(("--label=", "--add-label=")):
            labels += a.split("=", 1)[1].split(",")
        elif a in ("-f", "--fill", "--fill-first", "--fill-verbose"):
            fill = True
        i += 1
    return titulo, [label.strip() for label in labels], fill


def validar_titulo(titulo, negar):
    if not titulo.startswith(PREFIXO):
        negar.append(f'o título deve começar com "{PREFIXO.strip()} " seguido do título exato da issue')
        return
    resto = titulo[len(PREFIXO):].strip()
    if not resto:
        negar.append("o título está vazio depois do prefixo")
    if EMOJI_RE.search(titulo):
        negar.append("o título não pode ter emoji")
    if TIPO_RE.match(resto):
        negar.append("o título não leva tipo (feat:, fix:...); use o título da issue")


def main():
    evento = ler_evento()
    comando = (evento.get("tool_input") or {}).get("command", "")
    if "gh" not in comando or "pr" not in comando:
        return
    negar, perguntar = [], []
    try:
        partes = segmentos(extrair_heredocs(comando)[0])
    except ValueError:
        responder([], ["não consegui analisar o comando gh; confira antes de aprovar"], "validar-pr", evento)
        return

    for tokens in partes:
        tokens = sem_prefixos(tokens)
        if len(tokens) < 3 or os.path.basename(tokens[0]) != "gh" or tokens[1] != "pr":
            continue
        acao, args = tokens[2], tokens[3:]
        titulo, labels, fill = opcoes(args)
        if acao == "create":
            if fill or titulo is None:
                negar.append(f'informe --title no padrão "{PREFIXO}<título da issue>" (sem --fill)')
            else:
                validar_titulo(titulo, negar)
            if LABEL_OBRIGATORIA not in labels:
                negar.append(f'inclua --label "{LABEL_OBRIGATORIA}"')
            perguntar.append("confirme a criação do PR")
        elif acao == "edit":
            if titulo is not None:
                validar_titulo(titulo, negar)
            perguntar.append("confirme a edição do PR")

    responder(negar, perguntar, "validar-pr", evento)


if __name__ == "__main__":
    main()
