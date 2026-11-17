# Plano: etapas (1.2 nível 6) e notas por módulo (3.1 nível 1) — decidido em 2026-11-17

Decisões aprovadas pelo usuário. Implementar em sessão limpa, editando só com Edit/Write; hook alterado vem com casos em `hooks/testes/casos.json`; rodar `make check test`. Não fazer release sem pedido.

## 1.2 nível 6 — Task com etapas

**Motivo:** fin-23952 / fin-25050 (3 ocorrências): etapa tratada como task separada, fase editada à mão, dois documentos de PR, commits de 3 branches misturados; a etapa ficou com duas chaves (`fin-25050` nas métricas, `fin-23952.md` no documento). Padrão de 2026-11-17: uma mudança por PR.

**Estrutura (sem subpastas):**

```
.harness/tasks/
  fin-23952.md        ← task-mãe: Problema, Objetivo e a seção ## Etapas
  fin-25048.md        ← etapa, documento completo com "- **Task-mãe:** fin-23952" no topo
  fin-25048-pr.md
  fin-25050.md
  fin-25050-pr.md
```

- Mãe ganha `## Etapas`: tabela `| Etapa | Issue | Branch | Fase | PR |`. Fase atual da mãe: `etapas` enquanto houver etapa aberta.
- Cada etapa é um documento normal (mesmo modelo da skill `task`), com o campo `Task-mãe` no topo; Problema/Contexto/Fatos herdados da mãe por referência ("ver fin-23952.md"), sem copiar tudo.
- Branch da etapa: `<ID-etapa>/<slug>`, achada pelo prefixo como hoje → hooks (`task_atual`, `contexto_task`, `editar_sem_decisao`, `proteger_git`, `medir_contexto`) não mudam.

**Quem cria:** a `analise`, quando a issue tem mais de uma mudança, propõe as etapas na Rodada de decisão (uma pergunta: como dividir em branches/PRs). Aprovado, a skill `task` cria para cada etapa: sub-issue (se não existir), branch, documento da etapa e linha na tabela da mãe.

**Pontos a ajustar:**
- `task`: modo "etapa de <ID-mãe>" (sub-issue, branch, documento com Task-mãe, linha em ## Etapas).
- `analise`: Rodada de decisão propõe divisão em etapas quando houver mais de uma mudança; Decisões de cada etapa vão no documento dela.
- `contexto_task` (hook): se o documento tiver `Task-mãe`, injetar uma linha com a mãe e a fase das outras etapas (opcional; sem mudar a resolução pelo prefixo). Casos de teste.
- `commit` / `pr`: atualizam Fase e PR da linha da etapa na tabela da mãe.
- `fluxo`: Fechamento da etapa atualiza a tabela; a mãe fecha quando todas as etapas fecharem.
- `retro`: com ID da mãe, junta as sessões de todas as etapas (IDs da tabela ## Etapas).

## 3.1 nível 1 — Notas por módulo (armadilhas)

**Motivo:** retro fin-23952: preparar o ambiente local para validar a conciliação DDA (mocks, CNPJ, vínculo, ACL) levou ~70 min e o contexto foi de 143 mil para 260 mil tokens; fin-23957: ~20 de 45 turnos sobre ACL/borderô.

**Decisões:**
- **Onde:** reaproveitar a skill `estudar-modulo` do ERP (`.agents/skills/estudar-modulo/`): seção `## Armadilhas` no `estudo.md` de `tmp_ai_docs/estudos/<modulo>/` (local, fora do git). Buscar/criar com `node .agents/skills/estudar-modulo/scripts/listar-estudos.js --busca <termo>` e seguir `reference/persistir.md`. Não criar armazenamento paralelo no perro.
- **Conteúdo:** só o que custou tempo e não está no código: preparar ambiente local, mocks, dados de teste, permissões/ACL necessárias, termos do domínio e onde a regra se repete (ex.: cópias em `templates/`).
- **Quando:** no Fechamento da `fluxo`, o agente propõe as armadilhas da task e grava só o aprovado.

**Pontos a ajustar:**
- `fluxo` (Fechamento): passo "Armadilhas do módulo" com proposta e aprovação, gravando via `estudar-modulo`.
- Nível 2 (carregar na `analise`) fica para depois; registrar no roadmap se surgir a falha.
