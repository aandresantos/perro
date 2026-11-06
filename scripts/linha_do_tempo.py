"""Linha do tempo compacta de uma sessão do Claude Code, para a retro.

Uso: python3 linha_do_tempo.py <transcript.jsonl> [<transcript2.jsonl> ...]

Imprime, em ordem, uma linha por evento relevante: mensagens do usuário, skills e comandos,
ferramentas chamadas (com o argumento principal), subagentes, erros de ferramenta, avisos de
hooks e o tamanho do contexto a cada resposta. Corta textos longos: a retro precisa do formato
da conversa, não do conteúdo inteiro. Ignora as mensagens internas dos subagentes (sidechain).
"""

import json
import re
import sys

CORTE_USUARIO = 280
CORTE_ARG = 90


def curto(texto, limite):
    texto = re.sub(r"\s+", " ", str(texto)).strip()
    return texto if len(texto) <= limite else texto[:limite] + "…"


def argumento(nome, entrada):
    if nome in ("Agent", "Task"):
        return f"{entrada.get('subagent_type', 'general')}: {entrada.get('description', '')}"
    if nome == "Skill":
        return entrada.get("skill", "")
    for chave in ("command", "file_path", "pattern", "path", "url", "query", "notebook_path"):
        if entrada.get(chave):
            return entrada[chave]
    return ""


def texto_usuario(conteudo):
    if isinstance(conteudo, str):
        return conteudo
    partes = [b.get("text", "") for b in conteudo if isinstance(b, dict) and b.get("type") == "text"]
    return " ".join(partes)


def eventos(caminho):
    erros_pendentes = {}
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            try:
                e = json.loads(linha)
            except ValueError:
                continue
            if e.get("isSidechain"):
                continue
            hora = (e.get("timestamp") or "")[11:16]
            msg = e.get("message") or {}
            if e.get("type") == "user":
                conteudo = msg.get("content")
                if isinstance(conteudo, list):
                    for b in conteudo:
                        if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("is_error"):
                            nome = erros_pendentes.get(b.get("tool_use_id"), "ferramenta")
                            yield hora, "ERRO", f"{nome}: {curto(texto_usuario(b.get('content') or ''), CORTE_ARG)}"
                texto = texto_usuario(conteudo or "")
                if not texto.strip():
                    continue
                comando = re.search(r"<command-name>(.*?)</command-name>", texto)
                if comando:
                    args = re.search(r"<command-args>(.*?)</command-args>", texto, re.S)
                    yield hora, "COMANDO", f"{comando.group(1)} {curto(args.group(1) if args else '', CORTE_ARG)}"
                elif "<agent-message" in texto or "<task-notification>" in texto:
                    yield hora, "RETORNO", "resultado de subagente"
                elif texto.startswith("[Request interrupted"):
                    yield hora, "INTERROMPEU", "o usuário interrompeu a resposta"
                elif "hook" in texto.lower() and ("[perro/" in texto or "feedback" in texto.lower()):
                    yield hora, "HOOK", curto(texto, CORTE_ARG * 2)
                elif not texto.startswith("<"):
                    yield hora, "USUÁRIO", curto(texto, CORTE_USUARIO)
            elif e.get("type") == "assistant":
                for b in msg.get("content") or []:
                    if b.get("type") == "tool_use":
                        nome = b.get("name")
                        erros_pendentes[b.get("id")] = nome
                        tipo = "AGENTE" if nome in ("Agent", "Task") else "SKILL" if nome == "Skill" else "FERRAMENTA"
                        yield hora, tipo, f"{nome} {curto(argumento(nome, b.get('input') or {}), CORTE_ARG)}"
                uso = msg.get("usage")
                if uso:
                    total = sum(uso.get(k) or 0 for k in
                                ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
                    yield hora, "CONTEXTO", f"{total // 1000} mil"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for caminho in sys.argv[1:]:
        print(f"## {caminho}")
        ultimo_contexto = None
        for hora, tipo, texto in eventos(caminho):
            if tipo == "CONTEXTO":
                # imprime o contexto só quando muda de faixa (a cada 10 mil), para não poluir
                faixa = int(texto.split()[0]) // 10
                if faixa == ultimo_contexto:
                    continue
                ultimo_contexto = faixa
            print(f"{hora} {tipo:10} {texto}")


if __name__ == "__main__":
    main()
