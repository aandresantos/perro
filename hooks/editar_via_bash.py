"""Hook PreToolUse (Bash): nega edição de arquivo de código pelo shell.

Edições por sed -i, perl -i, redirecionamento, tee ou script (python/node) gravando arquivo
não aparecem como Edit/Write; os hooks exigir_testes e editar_sem_decisao e as métricas não as
enxergam. Por isso a edição de código deve passar pelas ferramentas Edit/Write.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import eh_codigo, extrair_heredocs, ler_evento, responder, segmentos  # noqa: E402

CAMINHO = r"""[^\s'"<>|;&()]+"""
SED_PERL_I = re.compile(r"\b(sed|perl)\s+(?:-[A-Za-z]*\s+)*(?:-[A-Za-z]*i[A-Za-z.]*|--in-place)\b(?P<resto>[^|;&]*)")
REDIRECIONA = re.compile(r"(?<![0-9&])>>?\s*(?P<alvo>" + CAMINHO + ")")
TEE = re.compile(r"\btee\s+(?:-[a-z]+\s+)*(?P<alvos>[^|;&]+)")
SCRIPT_GRAVA = re.compile(
    r"open\([^)]*['\"][wa]\+?['\"]|\.write_text\(|\.write_bytes\(|writeFileSync|writeFile\(|file_put_contents"
)
INTERPRETADOR = re.compile(r"\b(python3?|node|php|ruby|perl)\b")
PATH_CODIGO = re.compile(r"[\w./~-]+\.\w+")
LIT = r"""(?:"[^"\n]*"|'[^'\n]*'|`[^`\n]*`)"""
LITERAL = re.compile(LIT)
SO_LEITURA = re.compile(
    r"open\(\s*" + LIT + r"\s*(?:,\s*['\"]r[bt]?['\"]\s*)?\)"
    r"|Path\(\s*" + LIT + r"\s*\)\.read_(?:text|bytes)\("
    r"|\.replace\(\s*" + LIT + r"\s*,\s*" + LIT
)
INTERPOLADO = re.compile(r"[\w./~${}-]*[{][\w./~${}-]*\.\w+")


def codigos(texto):
    return [p for p in PATH_CODIGO.findall(texto) if eh_codigo(p)]


def literais_codigo(comando):
    """Só literais que são caminho, não nomes citados no texto gravado (retro fin-23575)."""
    sem_heredoc, scripts = extrair_heredocs(comando)
    try:
        scripts += [t for tokens in segmentos(sem_heredoc) for t in tokens]
    except ValueError:
        scripts.append(sem_heredoc)
    valores = (m.group(0)[1:-1].strip() for s in scripts for m in LITERAL.finditer(SO_LEITURA.sub("", s)))
    return [v for v in valores if (PATH_CODIGO.fullmatch(v) or INTERPOLADO.fullmatch(v)) and eh_codigo(v)]


def argumentos_codigo(comando):
    """Caminho passado como argumento ao interpretador (ex.: python3 - src/a.php <<'PY')."""
    sem_heredoc = extrair_heredocs(comando)[0]
    try:
        partes = segmentos(sem_heredoc)
    except ValueError:
        return []
    return [t for tokens in partes for t in tokens if " " not in t and PATH_CODIGO.fullmatch(t) and eh_codigo(t)]


def alvos_codigo(comando):
    alvos = []
    for m in SED_PERL_I.finditer(comando):
        alvos += codigos(m.group("resto"))
    for m in REDIRECIONA.finditer(comando):
        if eh_codigo(m.group("alvo")):
            alvos.append(m.group("alvo"))
    for m in TEE.finditer(comando):
        alvos += codigos(m.group("alvos"))
    if INTERPRETADOR.search(comando) and SCRIPT_GRAVA.search(comando):
        alvos += literais_codigo(comando) + argumentos_codigo(comando)
    return sorted(set(alvos))


def main():
    evento = ler_evento()
    comando = (evento.get("tool_input") or {}).get("command", "")
    alvos = alvos_codigo(comando)
    if not alvos:
        return
    nomes = ", ".join(os.path.basename(a) for a in alvos[:5])
    responder(
        [f"edição de código pelo shell ({nomes}); use as ferramentas Edit ou Write, para que os hooks "
         "de testes e de decisão e as métricas vejam a mudança"],
        [], "editar-via-bash", evento,
    )


if __name__ == "__main__":
    main()
