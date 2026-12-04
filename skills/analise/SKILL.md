---
name: analise
description: Analisa uma tarefa de desenvolvimento (bug, feature ou refactor) antes de qualquer implementação, com hipóteses, alternativas, plano de validação e nível de confiança. Use sempre que o usuário pedir análise, planejamento, investigação ou entendimento de uma tarefa, bug ou feature, quando for começar uma implementação não trivial, ou quando invocar /analise.
---

# Análise

Analise a tarefa antes de escrever qualquer código. Não implemente nada nesta etapa.

## Antes de começar

Leia `~/Documents/projects/perro/memoria/padroes.md`. Aplique cada padrão registrado nesta análise.
Se um padrão parecer conflitar com a tarefa, aponte o conflito em vez de ignorá-lo.

Se existir `.harness/tasks/<ID>.md` para a branch atual (o ID é o prefixo do nome da branch), leia o topo, Problema, Objetivo, Critérios de aceite e Lacunas, e use como contexto da tarefa. Trate as **Lacunas** na Rodada de decisão.
Se o documento tiver o campo **Task-mãe**, ele é uma etapa: leia também, no documento da mãe, o que a etapa herda por referência (Problema, Contexto relevante, Lacunas e Fatos observados). A recomendação de escopo da etapa cita o trecho da issue-mãe que a sustenta (retro fin-25420: a análise recomendou a listagem e o relatório impresso, e a mãe pedia o relatório personalizado).
Se a **Fase atual** já for `implementacao` ou posterior, ou se **Decisões** já estiver preenchida, avise e pergunte se é para refazer a análise; as novas decisões substituem as anteriores.

## Processo

1. **Classifique a tarefa** como bug, feature ou refactor. Se for uma mistura, escolha o tipo predominante e diga qual é a parte secundária.
   Se for bug e **Fatos observados** ainda estiver pendente (ou não houver documento e nenhuma investigação nesta conversa), rode antes a skill `investigar` e use o resultado. Se a investigação já foi feita, parta dos fatos, hipóteses e casos irmãos registrados; não refaça a exploração, só complete o que faltar para decidir.
2. **Separe** o que foi dito explicitamente do que você está deduzindo.
3. **Explore o código** antes de pensar em solução. Em feature e refactor, delegue o mapeamento ao agente `perro:investigador` com `Modo: mapa` e um pedido que se sustente sozinho (objetivo, área e o que já se sabe), e use o relatório; confira os `arquivo:linha` em que a abordagem vai se apoiar. Em tarefas pequenas, de um ou dois arquivos já conhecidos, explore direto. Mapeie: arquivos afetados, fluxo atual, quem consome o que será alterado (telas, serviços, pipelines, outros times) e testes existentes. Não proponha abordagem antes de terminar esta etapa; soluções pensadas antes da exploração tendem a ignorar o código real. Trate o que a task diz como hipótese: o que você confirmar no código, nos logs ou nos dados é fato observado, com `arquivo:linha`.
4. **Monte a análise** no formato abaixo.
5. **Revise a análise** (ver "Revisão") antes de entregar.

## Ênfase por tipo

- **Bug:** o foco é a causa, não o sintoma. Preencha a seção Hipóteses a partir da investigação. Para cada caso irmão do tipo **Mesmo defeito** ou **Não confirmado**, leve a pergunta "entra na correção?" para a Rodada de decisão, com a sua recomendação. O primeiro passo da Abordagem proposta é sempre o teste de reprodução (skill `reproduzir`): qual teste, em que nível e qual falha se espera.
- **Feature:** o foco é o comportamento esperado e o impacto em quem consome. Preencha Alternativas se houver mais de um caminho razoável.
- **Refactor:** o foco é preservar o comportamento atual. O plano de validação precisa provar que nada mudou para quem consome.

## Formato da resposta

Use estas seções nesta ordem. As marcadas como condicionais são omitidas quando não se aplicam. O formato fixo permite comparar análises ao longo do tempo.

### Tipo

Bug, feature ou refactor, com uma frase de justificativa.

### Objetivo entendido

Uma ou duas frases com o que precisa ser feito e por quê.

### Contexto de negócio

Para quem não conhece o módulo. Primeiro, o fluxo atual em linguagem de usuário, em 3 a 6 passos: quem faz o quê, em qual tela ou processo, e onde o problema ou a mudança entra. Depois, um glossário curto, de uma linha por termo, com os termos de domínio que a task usa (ex.: DDA, duplicata, competência), cada um ligado ao nome que tem no código. Inclua também os conceitos do módulo que o plano usa, mesmo que pareçam técnicos (ex.: ACL, perfil de usuário, módulo, borderô), dizendo em uma linha o que controlam na tela (retro fin-23957: cerca de 20 de 45 turnos foram perguntas desse tipo). Sem jargão de código aqui. Omita só quando a task não tiver termo de domínio.

### Contexto mapeado

- **Arquivos e módulos:** caminhos envolvidos.
- **Impacto:** quem consome o que será alterado e como pode ser afetado.
- **Testes existentes:** o que já cobre essa área, ou "Nenhum".

### Hipóteses (condicional: só bugs)

Para cada hipótese de causa:

- **Hipótese:** <causa provável>
- **A favor:** <evidência no código, logs ou na task>
- **Contra:** <o que enfraquece a hipótese>
- **Como confirmar:** <teste, log ou passo de reprodução>

Ordene da mais para a menos provável. Pergunte "por quê?" até chegar a uma causa que, corrigida, impede o problema de voltar.

### Premissas

Tudo que você está assumindo sem confirmação. Numere cada premissa.

### Riscos e casos de borda

O que pode quebrar, efeitos colaterais e cenários de erro.
Pergunta-guia: se isso quebrasse em produção, qual seria o motivo mais provável?

### Alternativas (condicional: só quando houver decisão real)

Duas abordagens, cada uma com prós, contras e custo. Termine com a recomendação e o motivo.
Omita se só houver um caminho razoável.

### Abordagem proposta

Passos de implementação em ordem, com o motivo de cada decisão relevante.
Se um passo troca ou remove um método que já existe, mostre por que não basta estender o atual e o histórico dele (`git log`, refactors recentes).

### Plano de validação

- **Testes automatizados:** o que criar ou ajustar.
- **Validação manual:** cenários a percorrer, incluindo casos de borda.
- **Equivalência** (quando um método existente é trocado): como provar que o resultado continua igual (ex.: comparar o antigo e o novo sobre a mesma massa de dados).
- **Depois do deploy:** o que observar (métricas, logs, alertas), se aplicável.

### Fora de escopo

O que você conscientemente decidiu não fazer.

### Padrões aplicados

Quais padrões de `padroes.md` influenciaram esta análise e onde.

### Revisão

O que foi ajustado na revisão e o nível de confiança.

### Rodada de decisão

A única pausa antes de implementar: tudo o que o usuário precisa decidir, junto, no fim da resposta. Cada pergunta é fechada, com as opções e a sua recomendação marcada. Um "sim" aceita todas as recomendações; para mudar, o usuário responde só o número e a opção (ex.: "2: b").

Formato de cada pergunta:

```markdown
**1. <tema>:** <pergunta>
- a) <opção> ← recomendado: <motivo em uma frase>
- b) <opção>
```

Perguntas obrigatórias, nesta ordem, quando se aplicam:

1. **Solução:** a abordagem proposta ou a alternativa (só se houver Alternativas).
2. **Etapas:** só quando a abordagem tiver mais de uma mudança que caiba em PR próprio (padrão: uma mudança por PR). Como dividir em branches/PRs: as etapas na ordem, cada uma com a mudança, a issue (existente ou a criar como sub-issue) e de qual etapa depende. Uma opção é sempre "uma branch e um PR só".
3. **Casos irmãos** (bug): entra na correção? Uma pergunta por caso, ou por grupo quando forem iguais.
4. **Testes:** quais testes criar ou ajustar; em bug, o teste de reprodução (nível e falha esperada).
5. **Logs e métricas:** sempre, mesmo quando a recomendação é "não adicionar". Se recomendar adicionar, diga qual log ou métrica, onde e seguindo qual padrão do módulo (o logger e a métrica que o código vizinho já usa, com `arquivo:linha`). Se recomendar não adicionar, diga por que os existentes bastam. Nada de log "porque pode ser útil".

Depois, as **Lacunas** e outras dúvidas que mudam a abordagem. Quando não houver recomendação possível (falta informação que só o usuário tem), marque a pergunta como `(aberta)`: ela não é aceita pelo "sim" e precisa de resposta.

Não pergunte o que o código, o documento ou um padrão já responde.

## Revisão

Antes de entregar, releia a análise como um revisor cético:

1. **Rastreabilidade:** cada afirmação sobre o código foi verificada na exploração? Marque com `(inferido)` o que não foi.
2. **Coerência:** a abordagem resolve o objetivo? Em bugs, ela ataca a hipótese mais provável? O plano de validação comprova o objetivo?
3. **Premissas escondidas:** existe alguma suposição usada na abordagem que não está listada em Premissas?
4. **Proporção:** a análise está do tamanho da tarefa? Corte o que não ajuda a decidir.

Corrija a análise e preencha a seção **Revisão** com:

- o que foi ajustado
- o nível de confiança: Alto, Médio ou Baixo, com uma frase de justificativa

Se a confiança for Baixa, diga isso no início da resposta e recomende responder as perguntas abertas da Rodada de decisão antes de implementar.

## Depois da análise

Se existir o documento da task, mude a **Fase atual** para `analise`.

Pare e aguarde a resposta da Rodada de decisão: um "sim" (aceita as recomendações), ajustes por número, ou uma diferença apontada.
Quando ele apontar uma diferença entre o que você fez e o que ele esperava, pergunte se deve memorizá-la (skill `memorizar`).

## Registrar a decisão

Só depois de uma aprovação explícita (o "sim" da Rodada de decisão, com as perguntas abertas respondidas), atualize o documento da task (substitua os marcadores `_Pendente: ..._`; em documentos antigos, crie as seções e o campo **Fase atual** que faltarem):

- **Fatos observados:** o que foi verificado no código, logs ou dados, com `arquivo:linha`. Nada `(inferido)` entra aqui. Se a `investigar` já registrou, só acrescente o que for novo. No topo, o **Contexto de negócio** da análise (fluxo e glossário), para não precisar ser reexplicado depois de um `/clear`.
- **Causa raiz:** a hipótese confirmada e como foi confirmada. Fora de bug, escreva "Não se aplica".
- **Casos irmãos:** onde o mesmo padrão aparece e se entra ou não. Troque cada `a decidir` da investigação pela resposta do usuário (`sim` ou `não`, com o motivo). Se não buscou, escreva "Não verificado" com o motivo.
- **Decisões:** a abordagem aprovada em passos curtos, o plano de validação e a decisão de logs e métricas (inclusive "não adicionar", com o motivo), já com os ajustes do usuário, cada item com a data. Nunca registre o que não foi aprovado.
- **Deixado de fora:** o Fora de escopo, cada item com o motivo.
- **Fase atual:** `implementacao`.

**Com divisão em etapas aprovada**, o documento analisado vira a task-mãe:

1. Na mãe, registre Fatos observados, Causa raiz, Casos irmãos e Deixado de fora como acima, e em **Decisões** só a divisão aprovada (etapas, ordem e dependências).
2. Rode a skill `task` no modo etapa ("etapa de <ID-mãe>"): ela cria a issue, a branch e o documento de cada etapa e a tabela `## Etapas`, e muda a Fase da mãe para `etapas`.
3. Em cada documento de etapa, registre as **Decisões** e o **Deixado de fora** que são dela, com a **Fase atual** `implementacao`, e atualize a coluna Fase da linha dela na mãe.

Responda em uma linha que o documento foi atualizado. Se o rumo mudar durante a implementação, registre a nova decisão em **Decisões** com `(ajuste AAAA-MM-DD)`, também só depois de aprovada.
