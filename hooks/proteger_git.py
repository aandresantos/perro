"""Hook PreToolUse (Bash): regras mecânicas de git que não dependem de o modelo lembrar.

Nega: commit em main/master, --amend, --no-verify, commit -a, git add em massa,
mensagem fora do padrão (uma linha, 60 a 85 caracteres, sem Co-Authored-By),
push forçado, push para main/master.
Pergunta: todo push válido, commits cuja mensagem não dá para verificar e commit em task cuja
Evidência não tem a revisão registrada (retros fin-23957 e fin-25050: commit antes da /revisao).
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import (  # noqa: E402
    branch_atual, extrair_heredocs, ler_evento, responder, secoes, segmentos, sem_prefixos, task_atual,
)

PROTEGIDAS = {"main", "master"}
MIN_MSG, MAX_MSG = 60, 85
ADD_EM_MASSA = {"-A", "--all", ".", "./", ":/", "*", "-u", "--update", "--no-ignore-removal"}
PUSH_FORCADO = ("--force", "--force-with-lease", "--force-if-includes", "--mirror")


def parse_git(tokens):
    """Devolve (subcomando, argumentos, diretório -C) ou None se não for git."""
    if not tokens or os.path.basename(tokens[0]) != "git":
        return None
    i, diretorio = 1, None
    while i < len(tokens) and tokens[i].startswith("-"):
        if tokens[i] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace"):
            if tokens[i] == "-C" and i + 1 < len(tokens):
                diretorio = tokens[i + 1]
            i += 2
        else:
            i += 1
    if i >= len(tokens):
        return None
    return tokens[i], tokens[i + 1:], diretorio


def resolver_heredoc(valor, corpos):
    m = re.search(r"__HEREDOC_(\d+)__", valor)
    if not m:
        return valor
    return corpos[int(m.group(1))]


def analisar_commit(args, corpos, branch, negar, perguntar):
    mensagens, arquivo_msg, desconhecida = [], None, False
    i = 0
    while i < len(args):
        a = args[i]
        prox = args[i + 1] if i + 1 < len(args) else None
        if a in ("--amend",):
            negar.append("commit --amend é proibido; crie um commit novo")
        elif a in ("--no-verify",):
            negar.append("--no-verify é proibido; corrija o que o hook do repositório apontou")
        elif a == "--all":
            negar.append("commit --all adiciona tudo; adicione os arquivos pelo nome com git add")
        elif a in ("-m", "--message"):
            mensagens.append(prox or "")
            i += 1
        elif a.startswith("--message="):
            mensagens.append(a.split("=", 1)[1])
        elif a in ("-F", "--file"):
            arquivo_msg = prox
            i += 1
        elif a.startswith("--file="):
            arquivo_msg = a.split("=", 1)[1]
        elif a in ("-C", "-c", "--reuse-message", "--reedit-message", "--fixup", "--squash") or a.startswith(
            ("--reuse-message=", "--reedit-message=", "--fixup=", "--squash=")
        ):
            desconhecida = True
            if "=" not in a:
                i += 1
        elif a.startswith("-") and not a.startswith("--") and len(a) > 1:
            # cluster de flags curtas: -am "msg", -nm "msg", -m"msg"
            for j, letra in enumerate(a[1:], start=1):
                if letra == "a":
                    negar.append("commit -a adiciona tudo; adicione os arquivos pelo nome com git add")
                elif letra == "n":
                    negar.append("-n (--no-verify) é proibido; corrija o que o hook do repositório apontou")
                elif letra in ("m", "F"):
                    resto = a[j + 1:]
                    valor = resto if resto else prox
                    if not resto:
                        i += 1
                    if letra == "m":
                        mensagens.append(valor or "")
                    else:
                        arquivo_msg = valor
                    break
        i += 1

    if branch in PROTEGIDAS:
        negar.append(f"commit direto na branch {branch} é proibido; crie uma branch da task")

    if mensagens:
        mensagem = "\n\n".join(resolver_heredoc(m, corpos) for m in mensagens)
    elif arquivo_msg == "-" and corpos:
        mensagem = corpos[0]
    else:
        mensagem = None

    if mensagem is not None and "$(" not in mensagem and "`" not in mensagem:
        validar_mensagem(mensagem, negar)
    else:
        desconhecida = True

    # Commit válido segue sem pausa: é local e a skill commit já confirmou a prévia com o usuário.
    if desconhecida:
        perguntar.append("commit com mensagem que o hook não consegue verificar; confira o padrão antes de aprovar")


def sem_revisao(diretorio):
    """True se a branch tem documento de task e a Evidência não registra a /revisao."""
    task = task_atual(diretorio)
    if not task or not os.path.exists(task[1]):
        return False
    with open(task[1], encoding="utf-8") as f:
        evidencia = secoes(f.read()).get("Evidência", "")
    return not re.search(r"revis[aã]o", evidencia, re.I)


def validar_mensagem(mensagem, negar):
    linhas = [linha for linha in mensagem.strip().splitlines() if linha.strip()]
    if not linhas:
        negar.append("mensagem de commit vazia")
        return
    if re.search(r"co-authored-by", mensagem, re.I):
        negar.append("mensagem com Co-Authored-By; remova linhas de atribuição")
    if len(linhas) > 1:
        negar.append("a mensagem deve ter uma única linha, sem corpo")
    tamanho = len(linhas[0].strip())
    if not MIN_MSG <= tamanho <= MAX_MSG:
        negar.append(f"a mensagem tem {tamanho} caracteres; use de {MIN_MSG} a {MAX_MSG}")


def analisar_add(args, negar):
    em_massa = [a for a in args if a in ADD_EM_MASSA]
    if em_massa:
        negar.append(f"git add {' '.join(em_massa)} adiciona em massa; adicione os arquivos pelo nome")


def analisar_push(args, branch, negar, perguntar):
    posicionais, apagar = [], False
    for a in args:
        if a in ("-f",) or a.startswith(PUSH_FORCADO):
            negar.append("push forçado é proibido")
        elif a in ("-d", "--delete"):
            apagar = True
        elif not a.startswith("-"):
            posicionais.append(a)
    refspecs = posicionais[1:]
    for ref in refspecs:
        if ref.startswith("+"):
            negar.append(f"refspec forçado ({ref}) é proibido")
        if ref.startswith(":"):
            apagar = True
        destino = ref.lstrip("+").split(":")[-1].removeprefix("refs/heads/")
        if destino in PROTEGIDAS:
            negar.append(f"push para {destino} é proibido")
    if not refspecs and branch in PROTEGIDAS:
        negar.append(f"push da branch {branch} é proibido")
    if apagar:
        perguntar.append("este push APAGA uma branch remota; confirme se é isso mesmo")
    else:
        perguntar.append("confirme o push")


def main():
    evento = ler_evento()
    comando = (evento.get("tool_input") or {}).get("command", "")
    if "git" not in comando:
        return
    cwd = evento.get("cwd") or os.getcwd()
    negar, perguntar = [], []
    try:
        limpo, corpos = extrair_heredocs(comando)
        partes = segmentos(limpo)
    except ValueError:
        if re.search(r"\bgit\b.*\b(commit|push)\b", comando, re.S):
            responder([], ["não consegui analisar o comando git; confira antes de aprovar"], "proteger-git", evento)
        return

    diretorio = cwd
    for tokens in partes:
        tokens = sem_prefixos(tokens)
        if tokens[:1] == ["cd"] and len(tokens) > 1:
            diretorio = os.path.join(diretorio, os.path.expanduser(tokens[1]))
            continue
        git = parse_git(tokens)
        if not git:
            continue
        sub, args, dir_c = git
        alvo = os.path.join(diretorio, dir_c) if dir_c else diretorio
        if sub == "commit":
            analisar_commit(args, corpos, branch_atual(alvo), negar, perguntar)
            if sem_revisao(alvo):
                perguntar.append("a Evidência da task não tem a revisão registrada; rode /revisao antes "
                                 "ou confirme o commit sem revisão")
        elif sub == "add":
            analisar_add(args, negar)
        elif sub == "push":
            analisar_push(args, branch_atual(alvo), negar, perguntar)

    responder(negar, perguntar, "proteger-git", evento)


if __name__ == "__main__":
    main()
