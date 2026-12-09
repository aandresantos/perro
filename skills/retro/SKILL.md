---
name: retro
description: Retrospectiva de uma task concluída, em sessão limpa. Delega ao agente retrospectivo a leitura das sessões, classifica cada falha (hook, ajuste de skill, padrão ou recusada), propõe os ajustes no harness, aplica o aprovado e fecha a task. Use ao fim de uma task, quando o usuário pedir retro ou retrospectiva, ou invocar /retro.
---

# Retro

O harness aprende com cada task. A retro olha como a task foi conduzida e propõe ajustes no perro. O usuário aprova; só o aprovado é aplicado.

## Sessão limpa

A retro avalia o comportamento do próprio agente; na mesma conversa da task, ela tende a justificar o que foi feito. Se esta conversa tiver o trabalho da task (implementação, revisão, PR), pare e peça: "Para a retro sem viés, digite `/clear` e depois `/retro`." Os dados vêm dos arquivos, não da conversa.

## 1. Juntar as fontes

- **Task:** ID pelo argumento ou pelo prefixo da branch; documento em `.harness/tasks/<ID>.md`.
  - **Task-mãe** (documento com a seção `## Etapas`): a retro é da task inteira. Junte também os documentos e as sessões de cada etapa (IDs da coluna Etapa) e passe todos ao `retrospectivo`.
- **Sessões:** em `~/.claude/perro/sessoes.jsonl` (ou `$PERRO_DADOS`), as linhas com `"task": "<ID>"` (com a mãe, cada um dos IDs: o da mãe e os das etapas), com o campo `transcript`. Linhas antigas sem `transcript`: o caminho é `~/.claude/projects/<cwd com / trocado por ->/<sessao>.jsonl`; confira com `ls`.
  - As linhas são cumulativas: cada retomada da mesma sessão grava uma linha nova com o total até ali. Some só a **última** linha de cada par (sessão, task). Uma sessão reaproveitada em outra task aparece com outro `task`; ignore essas linhas.
  - `duracao_min` é tempo de relógio entre a primeira e a última mensagem, não de trabalho. Em sessões retomadas, use turnos e tokens como medida de custo.
- **Hooks:** `hooks.jsonl` no mesmo diretório, filtrado pelas sessões.
- **Memória do harness:** em `~/Documents/projects/perro/`: `memoria/padroes.md`, a seção **Recusados** do `roadmap.md` e as retros anteriores em `memoria/retros/`.

Se não achar sessões da task, diga isso e pare.

## 2. Delegar a leitura

Chame o agente `perro:retrospectivo` com o ID, os caminhos dos transcripts, do documento e do diretório de dados. Ele devolve os achados com evidência e o custo por sessão.

## 3. Classificar e propor

Para cada achado relevante, escolha a ferramenta certa:

| Falha | Vira |
|---|---|
| Mecânica, verificável (ex.: comando proibido, ordem de passos) | Hook com casos de teste |
| Passo esquecido ou mal descrito | Ajuste na skill ou no agente |
| Preferência pontual do usuário | Padrão em `padroes.md` (skill `memorizar`) |
| Pausa que só gerou "sim" em todas as tasks recentes | Corte da pausa (ajuste na `fluxo`) |
| Não compensa | Recusada, com motivo, na seção **Recusados** do `roadmap.md` |

Antes de propor:

- Confira os **Recusados** do roadmap: não reproponha uma ideia recusada sem fato novo; se houver, cite-o.
- Confira as retros anteriores: se esta task contradiz um ajuste anterior (correção exagerada), proponha desfazê-lo.
- O harness só muda por falha observada: cada proposta cita o achado que a motivou. Uma ocorrência isolada de preferência vira padrão; de mecânica, vale esperar a segunda ocorrência, salvo se o custo foi alto.

Apresente como a rodada de decisão da `analise`: uma pergunta fechada por proposta, com a recomendação marcada; "sim" aceita todas; ajustes por número.

## 4. Aplicar o aprovado

- **Padrões:** pela skill `memorizar`.
- **Skills, agentes e hooks:** edite em `~/Documents/projects/perro/`. Hook novo ou alterado vem com casos em `hooks/testes/casos.json`; rode `make -C ~/Documents/projects/perro check test`. Não faça release: diga ao usuário para rodar `make release` no perro quando quiser.
- **Recusadas:** acrescente na tabela **Recusados** do `roadmap.md`, com o motivo e a data.
- **Roadmap:** se um ajuste aprovado conclui ou cria um nível, atualize a linha correspondente (nível novo cita a falha que o motivou).
- **Revisão do entregue:** com o `make check test` passando, chame o agente `perro:revisor`. Passe:
  - o escopo: `git -C ~/Documents/projects/perro diff` e os arquivos novos (`??` no `git status --short`);
  - o contrato: só as propostas aprovadas, com o achado que motivou cada uma, nunca a conversa;
  - as recusadas desta retro, como Deixado de fora;
  - o comando de teste: `make -C ~/Documents/projects/perro check test` (o perro não tem CLAUDE.md).

  Peça também:
  - o texto novo contradiz ou repete outra skill, agente, hook ou padrão?
  - a mudança cobre o achado inteiro, ou só a ocorrência citada?
  - a skill ficou maior do que precisa?
  - o hook alterado tem caso de teste para o comportamento novo e para o que não deve mudar?

  Trate os achados como em "Achados do revisor" da `fluxo`. Corrija os que cabem no aprovado. Os que mudam o escopo voltam ao usuário como nova proposta. Grave o veredito no registro da retro.
- **Registro da retro:** `memoria/retros/AAAA-MM-DD-<ID>.md` com o resumo, os achados, o que foi aprovado, o que foi recusado e o custo. Sem dados de clientes.

## 5. Fechar

Antes de mexer na fase, confirme com o usuário se a task terminou (na rodada de decisão). Se terminou, mude no documento da task a **Fase atual** para `concluida` e o **Próximo passo** para `—` e, se o topo tiver o campo **Worktree**, ofereça remover o worktree pela skill `worktree-task`; se for retro intermediária, não mexa na fase nem no documento.
Em etapa (campo **Task-mãe**), atualize também a coluna Fase da linha dela na mãe para `concluida`; se todas as etapas estiverem `concluida`, mude a Fase atual da mãe para `concluida`. Com o ID da mãe, faça o mesmo em cada etapa que terminou. Responda em poucas linhas: quantos ajustes aplicados, quantos recusados, o custo total da task e o lembrete do `make release` no perro, se algo mudou.
