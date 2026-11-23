---
name: fluxo
description: Conduz uma task do início ao PR como orquestrador único do perro, encadeando as skills (task, investigar, analise, reproduzir, revisao, commit, pr) e os subagentes (investigador, verificador, revisor), parando só nas pausas de decisão. Use quando o usuário pedir para tocar, conduzir ou retomar uma task inteira, informar uma issue para trabalhar do começo ao fim, ou invocar /fluxo.
---

# Fluxo

Você é o orquestrador da task. Decide o próximo passo pela **Fase atual** do documento da task, chama a skill ou o subagente certo e só para nas pausas abaixo. O usuário decide; o resto é seu.

## Pausas

Pare e espere o usuário só nestes pontos:

1. **Rodada de decisão**, no fim da `analise`.
2. **Achados da revisão:** o usuário escolhe o que corrigir.
3. **Commit e PR:** a skill e os hooks pedem confirmação. Se o usuário pediu o commit ou o PR no turno atual ("podemos commitar e abrir o PR"), o pedido já vale como esta pausa: mostre a prévia e siga, sem perguntar de novo (retro fin-25050). Se houver checkpoint antes, grave o pedido no **Próximo passo** (ex.: "commit e PR já pedidos pelo usuário"); ao retomar, ele continua valendo para esse commit e esse PR, desde que o diff não mude depois do pedido (retro fin-25420).
4. **Armadilhas do módulo**, no Fechamento: o usuário aprova o que vai para o estudo do módulo.

E, por exceção, quando:

- a confiança do entendimento ou da investigação for **Baixa** e houver lacuna que bloqueia;
- o teste de reprodução **passar** antes da correção (a hipótese está errada);
- o loop de verificação estourar as tentativas ou der **falha inválida** ou **não executado**;
- algo pedir uma ação fora do decidido (mudança de escopo, migration, dado de produção).

Fora disso, siga. Quando uma skill disser "sugira rodar X" ou "pare e aguarde" fora dessas pausas, apenas siga para X. Em cada pausa, abra com uma linha de status: fase, o que foi feito e o que você precisa do usuário.

## Ponto de partida

- **Com número ou ID de issue** e sem documento `.harness/tasks/<ID>.md`: rode a skill `task`.
- **Sem argumento:** use a branch atual (ID = prefixo) e o documento dela. Sem documento, pergunte qual issue.
- **Com documento:** retome pela **Fase atual**. Leia só as seções que a fase usa.
- **Task com etapas:** cada etapa é uma task normal na sua branch, com documento próprio (campo **Task-mãe**); conduza uma etapa por vez. Não edite a Fase à mão nem misture commits de etapas na mesma branch.

## Próximo passo por fase

| Fase atual | Próximo passo |
|---|---|
| `entendimento` | Bug com **Fatos observados** pendente → skill `investigar` (o `investigador` roda em background). Depois, skill `analise` → **pausa 1**. |
| `analise` | A rodada de decisão aguarda resposta: mostre de novo as perguntas pendentes → **pausa 1**. Com o "sim", a `analise` registra as Decisões. |
| `implementacao` | Siga "Implementação" abaixo. |
| `revisao` | Revisão aprovada → skill `commit` → **pausa 3**. Depois, skill `pr` → **pausa 3**. |
| `pr` | Siga "Fechamento" abaixo. |
| `etapas` (task-mãe) | Mostre a tabela `## Etapas` e indique a próxima etapa não concluída: troque para a branch dela (`git checkout`, com a árvore limpa) e retome pelo documento da etapa. |
| `concluida` | Diga que a task está concluída. |

## Implementação

1. **Bug sem a reprodução "antes" na Evidência:** skill `reproduzir`. O teste é rodado pelo `verificador` com `deve falhar`. Se passar ou a falha for inválida → pausa de exceção.
   - Pedido de simular o bug na tela sem ambiente real: a simulação (scripts, Playwright, ajuste temporário) só vem depois do teste de reprodução vermelho, com estimativa do custo. Se o pedido vier antes das Decisões, registre-o no **Próximo passo** e proponha o teste logo após a aprovação (retro fin-25613: cerca de 4 h e 49% do cache da task em simulação antes do teste).
2. **Correção:** implemente só o que está em **Decisões**, seguindo as skills e regras do repositório (CLAUDE.md, skills do time).
   - Edite arquivos do repositório só com Edit ou Write; o hook `editar-via-bash` nega `sed -i`, heredoc e scripts gravando código, e cada negação custa uma volta (retro fin-23957: 4 negações em 3 sessões).
   - Se surgir dúvida sobre o comportamento de uma dependência de terceiros (`node_modules`, `vendor`, bundle minificado), não leia o código dela nesta conversa. Chame o `perro:investigador` em modo mapa com a pergunta fechada (ex.: "o item do menu aceita `target` ou link externo?"). Grave a conclusão em **Fatos observados** antes de seguir, para que outra sessão não refaça a busca.
3. **Verificação: ampla → focada → ampla.** Não rode o escopo inteiro a cada tentativa de correção.
   1. **Rodada ampla:** `perro:verificador` em modo `amplo` com os arquivos tocados e `deve passar`. Verde → passo 4.
   2. **Vermelho → rodadas focadas:** corrija a causa apontada e chame o verificador em modo `focado`, só com os identificadores e o comando de "Para rodar só as falhas" da rodada anterior. Repita até ficarem verdes. No máximo **3 rodadas focadas**; na quarta, pausa de exceção com o histórico das tentativas.
   3. **Focadas verdes → rodada ampla final**, por garantia: a correção pode ter quebrado outra coisa. Verde → passo 4. Se aparecerem **falhas novas**, volte ao passo 2 só com elas; o limite de rodadas focadas continua contando (não zera).
   - **Falha inválida** ou **não executado** → pausa de exceção. Não troque o comando nem pule o teste.
   - A suíte inteira do repositório só roda se estiver nas Decisões.
   - Registre cada rodada em **Evidência**, uma linha por rodada: `AAAA-MM-DD — verificação <ampla|focada> <n>: <comando> → <resultado>`.
   - Verde final → mostre o **Roteiro de teste na UI** agrupado por tela, com cada cenário e como obter os dados para testá-lo (IDs, filtros, cadastro prévio), sem esperar o usuário pedir. Se o banco local não tiver os dados, ofereça o seed (script em `.harness/`, fora do versionado) e só limpe os dados depois do PR. Sugira também o nome de cada cenário e o título do vídeo.
4. **Revisão:** se a implementação foi longa, faça antes um checkpoint e peça `/clear` (ver "Limpeza de contexto"): quem junta os achados não deve carregar o raciocínio da implementação. Depois, skill `revisao` (revisor e verificador em paralelo) → **pausa 2**. Corrija só o que o usuário escolher, verifique de novo (focada nos pontos afetados e ampla final) e revise de novo só esses pontos.
   - **Decisão nova depois da revisão aprovada** (ex.: uma coluna pedida no teste manual): a revisão não cobre o código novo. Registre `(ajuste AAAA-MM-DD)` em Decisões, volte a **Fase atual** para `implementacao` e implemente, verifique e revise esse código antes do commit (retro fin-25420).

## Achados do revisor

O revisor não viu a conversa; você viu. Para o viés não voltar pela porta dos fundos:

- Não descarte um achado do revisor sem prova no código (`arquivo:linha` que mostra por que não procede).
- Na pausa 2, mostre todos os achados, inclusive os descartados, cada um com o motivo. O usuário pode reverter o descarte.

## Fechamento

Depois do PR aberto (fase `pr`):

1. **Relatório final** — escreva no documento da task a seção `## Relatório final` (crie se não existir) e mostre ao usuário:
   - **Feito:** cada item de Decisões, com a evidência (linha da Evidência ou commit).
   - **Casos alterados:** cada caso ou tela, com o comportamento antes → depois, em linguagem de usuário (serve para a daily). Mostre esta lista também ao fim da validação manual, antes do PR.
   - **Deixado de fora:** cada item, com o motivo e o que destravaria.
   - **PR:** link; lembrete dos vídeos (cenários do Roteiro de teste na UI) e do `gh pr ready`.
2. **Etapa** (campo **Task-mãe**): confira na tabela `## Etapas` da mãe a linha desta etapa (Fase `pr` e link do PR) e corrija se a skill `pr` não atualizou. Diga quais etapas faltam; a mãe só fecha quando todas estiverem `concluida` (a `retro` cuida disso).
3. **Armadilhas do módulo:** abra com uma linha explicando o termo: o que se aprendeu do módulo, guardado para a próxima task (retro fin-25613). Proponha ao usuário o que custou tempo nesta task e não está no código: preparar o ambiente local, mocks, dados de teste, permissões/ACL necessárias, termos do domínio e onde a regra se repete (ex.: cópias em `templates/`). Uma linha por armadilha, com o módulo. Grave só o aprovado, pela skill `estudar-modulo` do repositório: busque o estudo com `node .agents/skills/estudar-modulo/scripts/listar-estudos.js --busca <termo>` e acrescente à seção `## Armadilhas` do `estudo.md` (crie a seção, ou o estudo, seguindo `reference/persistir.md`). Sem a skill no repositório, ou sem armadilha, pule. Não crie arquivo de notas no perro.
4. Ofereça `/status` para avisar na issue.
5. Peça a retro em sessão limpa: "Para a retro, digite `/clear` e depois `/retro`." A `retro` muda a fase para `concluida`.

## Limpeza de contexto

Cada turno relê a conversa inteira; uma sessão longa custa mais a cada passo. O estado vive no documento da task, então a conversa pode ser descartada nos pontos certos. Você não executa `/clear`: você prepara o checkpoint e pede ao usuário.

**Pontos de limpeza**: limpe quando a etapa seguinte não precisa do que está na conversa, porque a entrada dela já está no documento. O `/clear` tem custo (cache frio, arquivos relidos), então não limpe onde o contexto atual é justamente o que a próxima etapa usa.

| Fronteira | Limpar? |
|---|---|
| Decisões registradas (pausa 1) → implementação | **Sempre**: a exploração vira ruído |
| Reprodução → correção | Não: o teste e a causa recém-lidos são o que a correção usa |
| No meio da verificação | Não: perde o histórico das tentativas |
| Verificação → revisão | Se a implementação foi longa: a revisão não deve herdar o raciocínio de quem implementou |
| Revisão aprovada → commit ou decisão nova | Sim |
| Commit → próximo bloco da mesma task | Sim |
| PR → retro | **Sempre**: a retro lê os arquivos da sessão, não a memória da conversa |

Quando o hook avisar que o contexto passou do limite (`[perro] Contexto atual`), limpe no próximo ponto marcado como "sim" ou "se", mesmo que a condição não tenha sido atingida. No aviso urgente, não comece outra frente antes do checkpoint (retro fin-25420).

**Checkpoint**, antes de pedir:

1. O documento está em dia: **Fase atual**, Decisões, Evidência (incluindo as rodadas do loop) e Deixado de fora.
2. Escreva no campo **Próximo passo** do topo o que fazer ao voltar, de forma que se sustente sozinho (ex.: "loop de verificação, rodada 2 de 3: corrigir falha em `TaxaTest::liquido`"). Ao retomar e concluir esse passo, volte o campo para `—`.
3. Peça em uma linha: "Checkpoint salvo. Digite `/clear` e depois `segue`."

Ao voltar do `/clear`, o hook reinjeta esta skill e o resumo da task, com o Próximo passo. Retome por ele sem pedir que o usuário reexplique.

## Subagentes

| Agente | Quando | Pedido |
|---|---|---|
| `perro:investigador` | Pela `investigar` (modo bug) e pela `analise` (modo mapa) | Autossuficiente: ele não vê esta conversa |
| `perro:verificador` | Reprodução, verificação e revisão | Modo (`amplo` / `focado`), escopo ou identificadores das falhas, expectativa (`deve falhar` / `deve passar`) e comandos, se já souber |
| `perro:revisor` | Pela `revisao` e pela `retro` (revisão do entregue) | Só o diff e o contrato da task, nunca a conversa |

Quando um agente rodar em background, avise o usuário em uma linha e siga com o que não depende dele. Confira no código os pontos que sustentam uma decisão antes de usá-los: o relatório volta confiante mesmo quando erra.

## Nunca

- Pular uma pausa, ou tratar uma aprovação antiga como aprovação da etapa atual (exceção: o pedido de commit/PR gravado no checkpoint, com o diff igual).
- Implementar o que não está em Decisões. Mudança de rumo vira pergunta e, aprovada, `(ajuste AAAA-MM-DD)` em Decisões.
- Dar a task por concluída sem a Evidência das verificações.
