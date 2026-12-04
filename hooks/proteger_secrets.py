"""Hook PreToolUse (Read, Edit, Write, MultiEdit, NotebookEdit, Grep, Bash): impede que o
Claude leia, edite, imprima ou adicione ao git arquivos de secrets. Regra corporativa:
secrets são citados pelo nome da variável, nunca pelo valor.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import extrair_heredocs, ler_evento, responder, segmentos  # noqa: E402

MODELOS_PERMITIDOS = re.compile(r"\.(example|sample|dist|template|tpl)$", re.I)
NOMES = {
    ".netrc", ".pgpass", ".npmrc", ".pypirc", ".git-credentials", "auth.json",
    "credentials", "credentials.json", "id_rsa", "id_dsa", "id_ecdsa", "id_ed25519",
}
EXTENSOES = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}
SECRETS_RE = re.compile(r"^(secrets?|service[-_]account.*)\.(ya?ml|json)$", re.I)
LEITORES = {
    "cat", "less", "more", "head", "tail", "bat", "batcat", "grep", "egrep", "fgrep", "rg", "ag",
    "awk", "gawk", "sed", "cut", "sort", "uniq", "strings", "xxd", "hexdump", "od", "base64",
    "nl", "tac", "diff", "cmp", "cp", "mv", "scp", "rsync", "curl", "wget", "tee", "vim", "vi",
    "nano", "code", "jq", "yq", "zip", "tar",
}
CLIENTES_BANCO = {"mysql", "mariadb", "mysqldump", "mariadb-dump", "mysqladmin", "mariadb-admin"}
SENHA_INLINE = re.compile(r"^(-p\S+|--password=\S+)$")
SENHA_VARIAVEL = re.compile(r"""(?:^|[\s=]|^-e)MYSQL_PWD=(?!['"]?\$)[^\s'"]""")
FERRAMENTAS_ARQUIVO = {"Read", "Edit", "Write", "MultiEdit", "NotebookEdit", "Grep"}


def eh_secret(caminho):
    if not caminho:
        return False
    base = os.path.basename(caminho.strip().lstrip("<@").rstrip("/"))
    if not base or MODELOS_PERMITIDOS.search(base):
        return False
    if base == ".env" or base.startswith(".env.") or base.endswith(".env"):
        return True
    return base in NOMES or os.path.splitext(base)[1].lower() in EXTENSOES or bool(SECRETS_RE.match(base))


def motivo(caminho):
    return (
        f"{os.path.basename(caminho.strip().lstrip('<@'))} guarda secrets: não leia, edite, imprima nem "
        "versione esse arquivo. Cite a variável pelo nome ou peça ao usuário para fazer a alteração."
    )


def senha_inline(tokens):
    """mysql/mariadb -p<valor> ou --password=<valor>, inclusive depois de docker exec; MYSQL_PWD=<valor> literal."""
    if any(SENHA_VARIAVEL.search(t) for t in tokens):
        return True
    for i, t in enumerate(tokens):
        if os.path.basename(t) in CLIENTES_BANCO:
            return any(SENHA_INLINE.match(a) for a in tokens[i + 1:])
    return False


def senha_no_comando(comando, profundidade=0):
    """Olha também o argumento de sh -c/bash -c e o corpo dos heredocs."""
    if profundidade > 2:
        return False
    try:
        sem_heredoc, corpos = extrair_heredocs(comando)
        partes = segmentos(sem_heredoc)
    except ValueError:
        return False
    for tokens in partes:
        if senha_inline(tokens):
            return True
        internos = [t for t in tokens if " " in t or "\n" in t]
        if any(senha_no_comando(t, profundidade + 1) for t in internos):
            return True
    return any(senha_no_comando(c, profundidade + 1) for c in corpos)


def analisar_bash(comando, negar):
    if senha_no_comando(comando):
        negar.append("senha do banco na linha de comando fica gravada no histórico e no transcript; use uma "
                     "variável já definida (ex.: -e MYSQL_PWD, MYSQL_PWD=\"$VAR\") ou o arquivo de opções do "
                     "container, sem imprimir o valor")
        return
    try:
        partes = segmentos(extrair_heredocs(comando)[0])
    except ValueError:
        return
    for tokens in partes:
        nome = os.path.basename(tokens[0]) if tokens else ""
        if nome == "printenv" or tokens in (["env"], ["export", "-p"]):
            negar.append("imprimir variáveis de ambiente expõe secrets; cite a variável pelo nome")
            continue
        alvos = tokens[1:]
        if nome == "git" and "add" in tokens:
            alvos = tokens[tokens.index("add") + 1:]
        elif nome not in LEITORES:
            continue
        for t in alvos:
            if not t.startswith("-") and eh_secret(t):
                negar.append(motivo(t))


def main():
    evento = ler_evento()
    ferramenta = evento.get("tool_name")
    entrada = evento.get("tool_input") or {}
    negar = []
    if ferramenta in FERRAMENTAS_ARQUIVO:
        caminho = entrada.get("file_path") or entrada.get("notebook_path") or entrada.get("path")
        if eh_secret(caminho):
            negar.append(motivo(caminho))
    elif ferramenta == "Bash":
        analisar_bash(entrada.get("command", ""), negar)
    responder(negar, [], "proteger-secrets", evento)


if __name__ == "__main__":
    main()
