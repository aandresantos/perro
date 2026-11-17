"""Hook SessionStart: ao abrir, retomar, limpar (/clear) ou compactar a sessão, injeta um
resumo da task da branch atual (fase, objetivo, decisões e o que ficou de fora), para o
Claude retomar de onde parou sem reexplicação. Só lê; nunca altera o documento.
Na sessão do agente perro:orquestrador (agent_type no evento), injeta também a skill fluxo.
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
    "pr": "PR aberto; fechamento da skill fluxo (relatório final, /status) e depois /clear + /retro.",
    "etapas": "task-mãe dividida em etapas; veja a seção Etapas e retome a próxima etapa aberta pela branch dela.",
    "concluida": "task concluída; nada a fazer salvo pedido do usuário.",
}


def linhas_etapas(conteudo):
    """Lê a tabela da seção Etapas da mãe e devolve [(etapa, fase)] pelos cabeçalhos."""
    linhas = [linha.strip() for linha in (conteudo or "").splitlines() if linha.strip().startswith("|")]
    if len(linhas) < 2:
        return []
    celulas = [[c.strip() for c in linha.strip("|").split("|")] for linha in linhas]
    cabecalho = [c.lower() for c in celulas[0]]
    if "etapa" not in cabecalho or "fase" not in cabecalho:
        return []
    i_etapa, i_fase = cabecalho.index("etapa"), cabecalho.index("fase")
    return [(c[i_etapa].lower(), c[i_fase] or "?") for c in celulas[2:] if len(c) > max(i_etapa, i_fase)]


def linha_mae(ident, caminho, texto):
    """Na etapa (campo Task-mãe), uma linha com a mãe e a fase das outras etapas."""
    mae = (campo_topo(texto, "Task-mãe") or "").strip("` ").lower()
    if not mae or mae in ("—", "-"):
        return None
    caminho_mae = os.path.join(os.path.dirname(caminho), f"{mae}.md")
    if not os.path.exists(caminho_mae):
        return f"Etapa da task-mãe {mae} (documento {caminho_mae} não encontrado)."
    texto_mae = open(caminho_mae, encoding="utf-8").read()
    fase_mae = (campo_topo(texto_mae, "Fase atual") or "desconhecida").split()[0].lower()
    outras = [f"{e} ({f})" for e, f in linhas_etapas(secoes(texto_mae).get("Etapas")) if e != ident]
    return (f"Etapa da task-mãe {mae} (fase {fase_mae}; documento {caminho_mae}). "
            f"Outras etapas: {', '.join(outras) if outras else 'nenhuma'}.")


def cortar(texto):
    return texto if len(texto) <= LIMITE_SECAO else texto[:LIMITE_SECAO].rstrip() + " […]"


def montar(ident, caminho, texto):
    partes = secoes(texto)
    titulo = next((linha[2:] for linha in partes[""].splitlines() if linha.startswith("# ")), ident)
    fase = (campo_topo(texto, "Fase atual") or "desconhecida").split()[0].lower()
    registrado = campo_topo(texto, "Próximo passo")
    if registrado in ("—", "-"):
        registrado = None
    linhas = [
        f"[perro] Task da branch atual: {titulo}",
        f"Documento: {caminho} (leia só as seções que a fase precisa)",
        f"Fase atual: {fase}. Próximo passo: {registrado or PROXIMO_PASSO.get(fase, 'confira o documento.')}",
    ]
    pr = campo_topo(texto, "PR")
    if pr and pr not in ("—", "-"):
        linhas.append(f"PR: {pr}")
    mae = linha_mae(ident, caminho, texto)
    if mae:
        linhas.append(mae)
    if partes.get("Objetivo"):
        linhas += ["", "Objetivo:", cortar(partes["Objetivo"])]
    decisoes = partes.get("Decisões")
    linhas += ["", "Decisões aprovadas:", "Nenhuma ainda." if pendente(decisoes) else cortar(decisoes)]
    fora = partes.get("Deixado de fora")
    if not pendente(fora):
        linhas += ["", "Deixado de fora:", cortar(fora)]
    return "\n".join(linhas)


def instrucoes_orquestrador():
    """Conteúdo da skill fluxo, sem o frontmatter. Faz o papel do pré-carregamento de skills,
    que não funciona no agente da sessão principal com corpo vazio."""
    caminho = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "skills", "fluxo", "SKILL.md")
    texto = open(caminho, encoding="utf-8").read()
    if texto.startswith("---"):
        texto = texto.split("---", 2)[2]
    return ("[perro] Esta sessão é o orquestrador do perro (agente perro:orquestrador). "
            "Siga as instruções da skill fluxo abaixo em toda task.\n" + texto.strip())


def main():
    evento = ler_evento()
    partes = []
    if str(evento.get("agent_type", "")).split(":")[-1] == "orquestrador":
        partes.append(instrucoes_orquestrador())
    task = task_atual(evento.get("cwd") or os.getcwd())
    if task:
        ident, caminho, _ = task
        if os.path.exists(caminho):
            partes.append(montar(ident, caminho, open(caminho, encoding="utf-8").read()))
        else:
            partes.append(f"[perro] A branch atual é da task {ident}, mas não há {caminho}. "
                          f"Se for trabalhar nela, sugira /task {ident} para criar o documento de contexto.")
    if not partes:
        return
    print(json.dumps({
        "hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "\n\n".join(partes)}
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
