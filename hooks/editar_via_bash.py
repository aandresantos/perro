"""Hook PreToolUse (Bash): nega edição de arquivo de código pelo shell.

Edições por sed -i, perl -i, redirecionamento, tee ou script (python/node) gravando arquivo
não aparecem como Edit/Write; os hooks exigir_testes e editar_sem_decisao e as métricas não as
enxergam. Por isso a edição de código deve passar pelas ferramentas Edit/Write.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import eh_codigo, ler_evento, responder  # noqa: E402

CAMINHO = r"""[^\s'"<>|;&()]+"""
SED_PERL_I = re.compile(r"\b(sed|perl)\s+(?:-[A-Za-z]*\s+)*(?:-[A-Za-z]*i[A-Za-z.]*|--in-place)\b(?P<resto>[^|;&]*)")
REDIRECIONA = re.compile(r"(?<![0-9&])>>?\s*(?P<alvo>" + CAMINHO + ")")
TEE = re.compile(r"\btee\s+(?:-[a-z]+\s+)*(?P<alvos>[^|;&]+)")
SCRIPT_GRAVA = re.compile(
    r"open\([^)]*['\"][wa]\+?['\"]|\.write_text\(|\.write_bytes\(|writeFileSync|writeFile\(|file_put_contents"
)
INTERPRETADOR = re.compile(r"\b(python3?|node|php|ruby|perl)\b")
PATH_CODIGO = re.compile(r"[\w./~-]+\.\w+")


def codigos(texto):
    return [p for p in PATH_CODIGO.findall(texto) if eh_codigo(p)]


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
        alvos += codigos(comando)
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
