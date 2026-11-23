"""Hook Stop: não deixa o Claude encerrar se editou código e não rodou testes depois.

Na primeira tentativa de encerrar, devolve o Claude ao trabalho pedindo os testes da área.
Na segunda (stop_hook_active), libera para não travar, mas registra em hooks.jsonl que
a sessão terminou sem teste, para a retro.
"""

import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import agora, eventos_ferramentas, ler_evento, ler_transcript, registrar  # noqa: E402


def pendentes(eventos):
    """Arquivos de código editados depois do último comando de teste."""
    arquivos = []
    for tipo, valor, _ in eventos:
        if tipo == "teste":
            arquivos = []
        elif valor not in arquivos:
            arquivos.append(valor)
    return arquivos


def ignorado_pelo_git(caminho):
    """Arquivo fora do versionado (ex.: config local) não entra no PR; não pede teste (retro fin-25613)."""
    pasta = os.path.dirname(caminho)
    while pasta and pasta != os.path.dirname(pasta) and not os.path.isdir(pasta):
        pasta = os.path.dirname(pasta)
    if not pasta:
        return False
    try:
        return subprocess.run(["git", "-C", pasta, "check-ignore", "-q", caminho],
                              capture_output=True, timeout=2).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def main():
    evento = ler_evento()
    arquivos = pendentes(eventos_ferramentas(ler_transcript(evento.get("transcript_path"))))
    arquivos = [a for a in arquivos if not ignorado_pelo_git(a)]
    if not arquivos:
        return

    if evento.get("stop_hook_active"):
        registrar("hooks.jsonl", {
            "quando": agora(),
            "sessao": evento.get("session_id"),
            "hook": "exigir-testes",
            "decisao": "liberado-sem-teste",
            "motivos": [f"{len(arquivos)} arquivo(s) de código sem teste depois da edição"],
        })
        return

    nomes = ", ".join(os.path.basename(a) for a in arquivos[:5])
    if len(arquivos) > 5:
        nomes += f" e mais {len(arquivos) - 5}"
    registrar("hooks.jsonl", {
        "quando": agora(),
        "sessao": evento.get("session_id"),
        "hook": "exigir-testes",
        "decisao": "block",
        "motivos": [f"{len(arquivos)} arquivo(s) de código sem teste depois da edição"],
    })
    print(json.dumps({
        "decision": "block",
        "reason": (
            f"[perro/exigir-testes] Você editou código ({nomes}) e nenhum comando de teste rodou depois. "
            "Busque os usos do que mudou e rode os testes, o lint e a checagem de tipos da área afetada, "
            "com os comandos do projeto (CLAUDE.md e skill de testes). "
            "Se não for possível ou não se aplicar, diga explicitamente ao usuário que os testes "
            "NÃO foram rodados e por quê, em vez de dar a tarefa como concluída."
        ),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
