"""Utilidades compartilhadas pelos hooks do perro: leitura do evento,
quebra do comando Bash em segmentos e resposta no formato do Claude Code."""

import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

HEREDOC_RE = re.compile(
    r"<<-?[ \t]*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1[^\n]*\n(.*?)\n[ \t]*\2[ \t]*(?=\n|$)",
    re.S,
)
OPERADORES = ("&&", "||", ";", "|", "&", "\n")


def ler_evento():
    return json.load(sys.stdin)


def extrair_heredocs(comando):
    """Troca cada heredoc por um marcador __HEREDOC_n__ e devolve os corpos."""
    corpos = []

    def troca(m):
        corpos.append(m.group(3))
        return f"__HEREDOC_{len(corpos) - 1}__"

    return HEREDOC_RE.sub(troca, comando), corpos


def segmentos(comando):
    """Quebra o comando em listas de tokens, uma por comando simples.
    Respeita aspas simples, duplas e escapes; separa por && || ; | & e quebra de linha."""
    resultado, atual, token = [], [], None
    i, aspas = 0, None
    while i < len(comando):
        c = comando[i]
        if aspas:
            if c == aspas:
                aspas = None
            elif c == "\\" and aspas == '"' and i + 1 < len(comando):
                i += 1
                token = (token or "") + comando[i]
            else:
                token = (token or "") + c
            i += 1
            continue
        if c in "'\"":
            aspas = c
            token = token or ""
            i += 1
            continue
        if c == "\\" and i + 1 < len(comando):
            if comando[i + 1] != "\n":
                token = (token or "") + comando[i + 1]
            i += 2
            continue
        op = next((o for o in OPERADORES if comando.startswith(o, i)), None)
        if op or c in " \t":
            if token is not None:
                atual.append(token)
                token = None
            if op:
                if atual:
                    resultado.append(atual)
                atual = []
                i += len(op)
            else:
                i += 1
            continue
        token = (token or "") + c
        i += 1
    if aspas:
        raise ValueError("aspas não fechadas")
    if token is not None:
        atual.append(token)
    if atual:
        resultado.append(atual)
    return resultado


def sem_prefixos(tokens):
    """Remove atribuições de variável (FOO=bar) e sudo/env/command do início."""
    i = 0
    while i < len(tokens) and (
        re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tokens[i]) or tokens[i] in ("sudo", "env", "command")
    ):
        i += 1
    return tokens[i:]


def branch_atual(diretorio):
    if "PERRO_HOOK_BRANCH" in os.environ:  # usado pelos testes
        return os.environ["PERRO_HOOK_BRANCH"] or None
    try:
        saida = subprocess.run(
            ["git", "-C", diretorio, "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return saida.stdout.strip() if saida.returncode == 0 else None


def dir_dados():
    """Onde o perro guarda métricas locais. Fora dos repositórios, para não sujar nenhum deles."""
    caminho = os.environ.get("PERRO_DADOS") or os.path.expanduser("~/.claude/perro")
    os.makedirs(caminho, exist_ok=True)
    return caminho


def registrar(arquivo, registro):
    """Acrescenta uma linha JSON ao arquivo de dados. Nunca derruba o hook."""
    try:
        with open(os.path.join(dir_dados(), arquivo), "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")
    except OSError:
        pass


def agora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ler_transcript(caminho):
    """Lê o histórico da sessão (JSONL) ignorando linhas inválidas e subagentes."""
    entradas = []
    if not caminho or not os.path.exists(caminho):
        return entradas
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except ValueError:
                continue
            if not d.get("isSidechain"):
                entradas.append(d)
    return entradas


def blocos(entrada):
    conteudo = (entrada.get("message") or {}).get("content")
    return conteudo if isinstance(conteudo, list) else []


def responder(negar, perguntar, origem, evento=None):
    """Nega se houver qualquer motivo para negar; senão pergunta; senão segue o fluxo normal.
    Toda decisão fica registrada em hooks.jsonl para a retro."""
    if negar:
        decisao, motivos = "deny", negar
    elif perguntar:
        decisao, motivos = "ask", perguntar
    else:
        return
    registrar("hooks.jsonl", {
        "quando": agora(),
        "sessao": (evento or {}).get("session_id"),
        "hook": origem,
        "decisao": decisao,
        "motivos": motivos,
    })
    motivo = f"[perro/{origem}] " + " | ".join(motivos)
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decisao,
            "permissionDecisionReason": motivo,
        }
    }, ensure_ascii=False))


# --- Detecção usada pelos hooks de Stop e de métricas -------------------------

FERRAMENTAS_EDICAO = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
EXTENSOES_CODIGO = {
    ".php", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".py",
    ".go", ".rb", ".java", ".kt", ".cs", ".scss", ".css",
}
CAMINHOS_IGNORADOS = ("/.harness/", "/memoria/", "/.claude/", "/node_modules/", "/vendor/")
TESTE_RE = re.compile(
    r"\b(yarn|npm|pnpm|bun)\s+(run\s+)?test[\w:.-]*"
    r"|\b(jest|vitest|phpunit|pest|pytest|playwright)\b"
    r"|\bartisan\s+test\b|\bcomposer\s+(run\s+)?test\b"
    r"|\bpython3?\s+-m\s+(pytest|unittest)\b|\bgo\s+test\b|\bmake\b[^|;&\n]*\btest\b"
    r"|hooks/testes/rodar\.py"
)


def eh_temporario(caminho):
    """Scripts descartáveis em /tmp não são código da task (retro fin-23952)."""
    if not os.path.isabs(caminho):
        return False
    bases = {"/tmp", tempfile.gettempdir()}
    return any(caminho.startswith(b.rstrip("/") + "/") for b in bases)


def eh_codigo(caminho):
    if not caminho or eh_temporario(caminho):
        return False
    normalizado = "/" + caminho.lstrip("/")
    if any(p in normalizado for p in CAMINHOS_IGNORADOS):
        return False
    return os.path.splitext(caminho)[1].lower() in EXTENSOES_CODIGO


def eh_teste(comando):
    extra = os.environ.get("PERRO_TESTE_REGEX")
    return bool(TESTE_RE.search(comando) or (extra and re.search(extra, comando)))


def eventos_ferramentas(entradas):
    """Lista ordenada de (tipo, valor, id) para edições de código e comandos de teste."""
    eventos = []
    for e in entradas:
        if e.get("type") != "assistant":
            continue
        for b in blocos(e):
            if b.get("type") != "tool_use":
                continue
            entrada = b.get("input") or {}
            if b.get("name") in FERRAMENTAS_EDICAO:
                caminho = entrada.get("file_path") or entrada.get("notebook_path")
                if eh_codigo(caminho):
                    eventos.append(("edicao", caminho, b.get("id")))
            elif b.get("name") == "Bash" and eh_teste(entrada.get("command", "")):
                eventos.append(("teste", entrada.get("command", ""), b.get("id")))
            elif b.get("name") in ("Agent", "Task") and str(entrada.get("subagent_type", "")).split(":")[-1] == "verificador":
                eventos.append(("teste", "agente verificador", b.get("id")))
    return eventos


# --- Estado da task (.harness/tasks/<ID>.md) -----------------------------------

# fin-N/slug no checkout principal; fin-N-slug em worktree, pois o criar.sh do tinyerp recusa "/".
ID_TASK_RE = re.compile(r"^([A-Za-z]+-\d+)(?:[/-]|$)")


def raiz_repo(diretorio):
    if "PERRO_HOOK_RAIZ" in os.environ:  # usado pelos testes
        return os.environ["PERRO_HOOK_RAIZ"] or None
    try:
        saida = subprocess.run(
            ["git", "-C", diretorio, "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=3,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return saida.stdout.strip() if saida.returncode == 0 else None


def _git(diretorio, *args):
    try:
        saida = subprocess.run(["git", "-C", diretorio, *args], capture_output=True, text=True, timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return saida.stdout.strip() if saida.returncode == 0 else None


def raiz_principal(diretorio):
    """Checkout principal do repo, onde fica o .harness/ compartilhado pelos worktrees."""
    if "PERRO_HOOK_RAIZ" in os.environ:  # usado pelos testes
        return os.environ.get("PERRO_HOOK_PRINCIPAL") or os.environ["PERRO_HOOK_RAIZ"] or None
    comum = _git(diretorio, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if not comum:
        return None
    # Em submódulo o common dir é .git/modules/<repo> e o checkout vem do core.worktree (mesma regra do criar.sh).
    cfg = (_git(comum, "config", "-f", os.path.join(comum, "config.worktree"), "--get", "core.worktree")
           or _git(comum, "config", "-f", os.path.join(comum, "config"), "--get", "core.worktree"))
    if cfg:
        return os.path.realpath(os.path.join(comum, cfg))
    if os.path.basename(comum) == ".git":
        return os.path.dirname(comum)
    return raiz_repo(diretorio)


def task_atual(diretorio):
    """Devolve (id, caminho do documento, raiz do checkout atual) da task da branch atual, ou None.
    O documento fica no checkout principal mesmo em worktree; o caminho vem mesmo que o arquivo não exista."""
    m = ID_TASK_RE.match(branch_atual(diretorio) or "")
    raiz = raiz_repo(diretorio)
    if not m or not raiz:
        return None
    ident = m.group(1).lower()
    principal = raiz_principal(diretorio) or raiz
    return ident, os.path.join(principal, ".harness", "tasks", f"{ident}.md"), raiz


def secoes(texto):
    """Mapeia cada título '## X' para o conteúdo até o próximo título; o topo fica em ''."""
    resultado, atual = {"": []}, ""
    for linha in texto.splitlines():
        if linha.startswith("## "):
            atual = linha[3:].strip()
            resultado[atual] = []
        else:
            resultado[atual].append(linha)
    return {k: "\n".join(v).strip() for k, v in resultado.items()}


def campo_topo(texto, nome):
    m = re.search(rf"^- \*\*{re.escape(nome)}:\*\*\s*(.+)$", texto, re.M)
    return m.group(1).strip() if m else None


def pendente(conteudo):
    """Seção vazia ou só com marcadores _Pendente: ..._ conta como não preenchida."""
    linhas = [linha.strip() for linha in (conteudo or "").splitlines() if linha.strip()]
    return all(linha.startswith("_Pendente") for linha in linhas)
