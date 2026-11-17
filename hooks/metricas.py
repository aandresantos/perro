"""Hook SessionEnd: resume o custo e o uso da sessão em sessoes.jsonl (fora do repositório).

Só números e nomes de ferramentas; nada do conteúdo da conversa é gravado.
"""

import json
import os
import re
import sys
from collections import Counter
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perro_shell import (  # noqa: E402
    FERRAMENTAS_EDICAO, agora, blocos, dir_dados, eventos_ferramentas, ler_evento, ler_transcript, raiz_repo,
    eh_temporario, registrar,
)

CAMPOS_TOKENS = {
    "entrada": "input_tokens",
    "saida": "output_tokens",
    "cache_lido": "cache_read_input_tokens",
    "cache_criado": "cache_creation_input_tokens",
}


def eh_turno_usuario(e):
    if e.get("type") != "user" or e.get("isMeta"):
        return False
    conteudo = (e.get("message") or {}).get("content")
    if isinstance(conteudo, str):
        return bool(conteudo.strip())
    return any(b.get("type") == "text" for b in conteudo or []) and not any(
        b.get("type") == "tool_result" for b in conteudo or []
    )


def tokens(entradas):
    por_mensagem = {}
    for e in entradas:
        msg = e.get("message") or {}
        if e.get("type") == "assistant" and msg.get("usage"):
            por_mensagem[msg.get("id") or e.get("uuid")] = msg["usage"]
    total = {nome: sum(u.get(campo) or 0 for u in por_mensagem.values()) for nome, campo in CAMPOS_TOKENS.items()}
    return total, len(por_mensagem)


def duracao_min(entradas):
    datas = []
    for e in entradas:
        try:
            datas.append(datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")))
        except (KeyError, ValueError, AttributeError):
            continue
    return round((max(datas) - min(datas)).total_seconds() / 60, 1) if datas else 0


def dentro(caminho, raiz):
    caminho, raiz = os.path.realpath(caminho), os.path.realpath(raiz)
    return caminho == raiz or caminho.startswith(raiz.rstrip("/") + "/")


def arquivos_editados(entradas, cwd):
    """Caminhos editados, sem rascunhos em /tmp nem planos em ~/.claude (não dizem de qual repo é a sessão)."""
    caminhos = []
    for e in entradas:
        if e.get("type") != "assistant":
            continue
        for b in blocos(e):
            if b.get("type") == "tool_use" and b.get("name") in FERRAMENTAS_EDICAO:
                entrada = b.get("input") or {}
                caminho = entrada.get("file_path") or entrada.get("notebook_path")
                if not caminho:
                    continue
                caminho = os.path.join(e.get("cwd") or cwd, caminho)
                if not eh_temporario(caminho) and "/.claude/" not in caminho:
                    caminhos.append(caminho)
    return caminhos


def decisoes_hooks(sessao):
    contagem = Counter()
    caminho = os.path.join(dir_dados(), "hooks.jsonl")
    if not sessao or not os.path.exists(caminho):
        return {}
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            try:
                d = json.loads(linha)
            except ValueError:
                continue
            if d.get("sessao") == sessao:
                contagem[f"{d.get('hook')}:{d.get('decisao')}"] += 1
    return dict(contagem)


def main():
    evento = ler_evento()
    entradas = ler_transcript(evento.get("transcript_path"))
    if not entradas:
        return

    ferramentas, erros_teste = Counter(), 0
    ids_teste = set()
    eventos = eventos_ferramentas(entradas)
    for tipo, _, ident in eventos:
        if tipo == "teste":
            ids_teste.add(ident)
    for e in entradas:
        for b in blocos(e):
            if b.get("type") == "tool_use":
                ferramentas[b.get("name")] += 1
            elif b.get("type") == "tool_result" and b.get("tool_use_id") in ids_teste and b.get("is_error"):
                erros_teste += 1

    total, respostas = tokens(entradas)
    # O cwd do SessionEnd é o último cd do shell; o repo da sessão é o do primeiro cwd (retro plano etapas-e-notas).
    cwd = next((e.get("cwd") for e in entradas if e.get("cwd")), None) or evento.get("cwd") or ""
    raiz = (raiz_repo(cwd) if cwd else None) or cwd.rstrip("/")
    branch = next((e.get("gitBranch") for e in reversed(entradas)
                   if e.get("gitBranch") and (not e.get("cwd") or dentro(e["cwd"], raiz))), None)
    task = re.match(r"^([A-Za-z]+-\d+)/", branch or "")
    editados = arquivos_editados(entradas, cwd)
    if task and editados and not any(dentro(c, raiz) for c in editados):
        task = None

    registrar("sessoes.jsonl", {
        "quando": agora(),
        "sessao": evento.get("session_id"),
        "transcript": evento.get("transcript_path"),
        "agente": evento.get("agent_type"),
        "motivo_fim": evento.get("reason"),
        "repo": os.path.basename(raiz),
        "branch": branch,
        "task": task.group(1).lower() if task else None,
        "duracao_min": duracao_min(entradas),
        "turnos_usuario": sum(eh_turno_usuario(e) for e in entradas),
        "respostas_modelo": respostas,
        "tokens": total,
        "relido_por_gerado": round(total["cache_lido"] / total["saida"], 1) if total["saida"] else None,
        "ferramentas": dict(ferramentas.most_common()),
        "edicoes_codigo": sum(t == "edicao" for t, _, _ in eventos),
        "comandos_teste": len(ids_teste),
        "comandos_teste_com_erro": erros_teste,
        "hooks": decisoes_hooks(evento.get("session_id")),
    })


if __name__ == "__main__":
    main()
