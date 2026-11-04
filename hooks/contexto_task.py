"""Hook SessionStart: ao abrir, retomar, limpar (/clear) ou compactar a sessão, injeta um
resumo da task da branch atual (fase, objetivo, decisões e o que ficou de fora), para o
Claude retomar de onde parou sem reexplicação. Só lê; nunca altera o documento.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import campo_topo, ler_evento, pendente, secoes, task_atual  # noqa: E402

LIMITE_SECAO = 1500
PROXIMO_PASSO = {
    "entendimento": "se for bug e Fatos observados estiver pendente, /investigar; depois /analise.",
    "analise": "a análise aguarda aprovação; retome a análise e, aprovada, registre as Decisões no documento.",
    "implementacao": "implementar só o que está em Decisões (em bug, /reproduzir antes da correção); ao fechar o bloco, /revisao.",
    "revisao": "com a revisão aprovada, /commit e depois /pr.",
    "pr": "PR aberto; acompanhar a revisão e usar /status para avisar na issue.",
    "concluida": "task concluída; nada a fazer salvo pedido do usuário.",
}


def cortar(texto):
    return texto if len(texto) <= LIMITE_SECAO else texto[:LIMITE_SECAO].rstrip() + " […]"


def montar(ident, caminho, texto):
    partes = secoes(texto)
    titulo = next((linha[2:] for linha in partes[""].splitlines() if linha.startswith("# ")), ident)
    fase = (campo_topo(texto, "Fase atual") or "desconhecida").split()[0].lower()
    linhas = [
        f"[perro] Task da branch atual: {titulo}",
        f"Documento: {caminho} (leia só as seções que a fase precisa)",
        f"Fase atual: {fase}. Próximo passo: {PROXIMO_PASSO.get(fase, 'confira o documento.')}",
    ]
    pr = campo_topo(texto, "PR")
    if pr and pr not in ("—", "-"):
        linhas.append(f"PR: {pr}")
    if partes.get("Objetivo"):
        linhas += ["", "Objetivo:", cortar(partes["Objetivo"])]
    decisoes = partes.get("Decisões")
    linhas += ["", "Decisões aprovadas:", "Nenhuma ainda." if pendente(decisoes) else cortar(decisoes)]
    fora = partes.get("Deixado de fora")
    if not pendente(fora):
        linhas += ["", "Deixado de fora:", cortar(fora)]
    return "\n".join(linhas)


def main():
    evento = ler_evento()
    task = task_atual(evento.get("cwd") or os.getcwd())
    if not task:
        return
    ident, caminho, _ = task
    if os.path.exists(caminho):
        contexto = montar(ident, caminho, open(caminho, encoding="utf-8").read())
    else:
        contexto = (f"[perro] A branch atual é da task {ident}, mas não há {caminho}. "
                    f"Se for trabalhar nela, sugira /task {ident} para criar o documento de contexto.")
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": contexto}
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
