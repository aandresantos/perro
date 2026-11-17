# Retro: plano etapas-e-notas (1.2 nível 6 e 3.1 nível 1), v1.11.2 — 2026-11-17

## Resumo

O plano `memoria/planos/2026-11-17-etapas-e-notas.md` foi escrito na sessão da retro de fin-23957 e fin-25050 (40867899) e implementado em sessão limpa (1c8cbc7b). Todos os pontos a ajustar estão no diff da v1.11.2. As regras do plano foram cumpridas: sessão limpa; 46 Edit e nenhuma edição por shell; 58 linhas de casos para o `contexto_task`; `make check test` sem erro; release só a pedido. O usuário não precisou corrigir nada.

## Achados

1. Implementação completa. Fica uma lacuna sem teste: a atualização da tabela Etapas pelas skills `commit` e `retro` é só texto de skill. Sem proposta até falhar na prática.
2. O `editar-via-bash` barrou a edição de `.py` por heredoc em 40867899. O agente refez com Read e Edit. O bloqueio foi devido.
3. Retro, aplicação, release e plano na mesma sessão (40867899), com 4 avisos do `medir-contexto` (até 136 mil tokens). → recusado.
4. A pausa sobre onde guardar as notas só gerou "sim". → recusado.
5. Uma chamada ao `retrospectivo` foi descartada por mudança de pedido. → recusado.
6. O commit b09804d saiu com "make[1]: Entering directory" na mensagem: chamado por outro make, o `$(MAKE) -s version` imprime o diretório. → Makefile.
7. As métricas gravaram as duas sessões como task fin-23963, porque a task vem da branch do cwd e os arquivos editados estavam em outro repo. Também gravaram uma delas como repo "estudar-modulo", porque o `repo` vinha do `cd` final do shell. → `metricas`.

## Aprovado e aplicado

- Makefile: `$(MAKE) -s --no-print-directory version` na mensagem do commit.
- `metricas`: `repo` pela raiz git do primeiro cwd do transcript; `task: null` quando todas as edições caem fora desse repo. O `rodar.py` aceita `["cwd", ...]` no transcript simulado. 3 casos novos e o caso antigo ajustado; 119/119 passando.
- Roadmap: 1.5 nível 8.

- Pedido do usuário depois da retro: `retro` ganhou o passo "Revisão do entregue" com o `perro:revisor` (roadmap 1.4 nível 6). Motivo: uma retro da retro anterior encontrou mudanças que a primeira deixou passar.

## Revisão do entregue (revisor)

Veredito: 4 propostas feitas, sem escopo extra; 2 achados médios e 2 baixos, todos corrigidos:
- `metricas`: edições em `/tmp` e em `~/.claude` tiravam a task da sessão → ignoradas.
- `retro`: o escopo só com `git diff` não mostrava arquivos novos → passa também os `??`, as recusadas como Deixado de fora e o comando de teste; os achados seguem "Achados do revisor" da `fluxo`.
- `metricas`: a branch vinha da última entrada, mesmo de outro repo → vem da última entrada dentro da raiz.
- `metricas`: caminho relativo e symlink → `realpath` e junção com o cwd.
- Referências ao revisor atualizadas em `agents/revisor.md` e `fluxo`.

Mais 4 casos (mista, `/tmp`/plano, relativo, subdiretório); 123/123 passando. Sem caso para a branch de outro repo: o `rodar.py` grava a mesma `gitBranch` em todas as entradas.

## Recusado

- Exigir `/clear` entre retro, aplicação e planejamento: o plano em disco e o `/clear` antes da implementação funcionaram.
- Cortar a pausa das notas por módulo: ocorrência única.
- A chamada descartada ao `retrospectivo`: foi mudança de pedido do usuário.

## Custo

| Sessão | Papel | Turnos usuário / modelo | Saída | Cache lido | Cache criado |
|---|---|---|---|---|---|
| 40867899 | retro fin-23957/fin-25050 + plano | 7 / 43 | 36,3 mil | 4,19 mi | 117 mil |
| 1c8cbc7b | implementação | 4 / 24 | 20,1 mil | 1,84 mi | 84 mil |
| **Total** | | **11 / 67** | **56,4 mil** | **6,03 mi** | **201 mil** |

As duas linhas em `sessoes.jsonl` estão marcadas como fin-23963 por causa do achado 7; na retro de fin-23963, ignore-as.
