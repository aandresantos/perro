"""Hook UserPromptSubmit: na sessão do orquestrador ou em qualquer sessão com documento de task
na branch atual, mede o contexto atual e, acima do limite, avisa o modelo para salvar um
checkpoint e pedir /clear no próximo ponto de limpeza.

O modelo não executa /clear; só o usuário. Este hook dá ao orquestrador o número que ele não
enxerga sozinho. O contexto é o tamanho da última requisição: input + cache lido + cache criado.
Limite em PERRO_LIMITE_CONTEXTO (tokens; padrão 120000). Abaixo do limite, não injeta nada.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import ler_evento, ler_transcript, task_atual  # noqa: E402

LIMITE_PADRAO = 120000


def contexto_atual(entradas):
    for e in reversed(entradas):
        uso = (e.get("message") or {}).get("usage") if e.get("type") == "assistant" else None
        if uso:
            return sum(uso.get(k) or 0 for k in
                       ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    return 0


def em_task(evento):
    task = task_atual(evento.get("cwd") or os.getcwd())
    return bool(task) and os.path.exists(task[1])


def main():
    evento = ler_evento()
    orquestrador = str(evento.get("agent_type", "")).split(":")[-1] == "orquestrador"
    if not orquestrador and not em_task(evento):
        return
    try:
        limite = int(os.environ.get("PERRO_LIMITE_CONTEXTO") or LIMITE_PADRAO)
    except ValueError:
        limite = LIMITE_PADRAO
    tamanho = contexto_atual(ler_transcript(evento.get("transcript_path")))
    if tamanho < limite:
        return
    aviso = (f"[perro] Contexto atual: ~{tamanho // 1000} mil tokens (limite {limite // 1000} mil). "
             "Cada turno relê tudo isso. No próximo ponto de limpeza da skill fluxo (fora do orquestrador, "
             "ao fim da etapa atual), salve o checkpoint no documento da task e peça ao usuário /clear "
             "seguido de 'segue'. Não interrompa uma etapa no meio para isso.")
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": aviso}
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
