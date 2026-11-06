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
3. **Commit e PR:** a skill e os hooks pedem confirmação.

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

## Próximo passo por fase

| Fase atual | Próximo passo |
|---|---|
| `entendimento` | Bug com **Fatos observados** pendente → skill `investigar` (o `investigador` roda em background). Depois, skill `analise` → **pausa 1**. |
| `analise` | A rodada de decisão aguarda resposta: mostre de novo as perguntas pendentes → **pausa 1**. Com o "sim", a `analise` registra as Decisões. |
| `implementacao` | Siga "Implementação" abaixo. |
| `revisao` | Revisão aprovada → skill `commit` → **pausa 3**. Depois, skill `pr` → **pausa 3**. |
| `pr` | PR aberto: lembre os vídeos e o `gh pr ready`; ofereça `/status`. Nada mais sem pedido. |
| `concluida` | Diga que a task está concluída. |


## Implementação

1. **Bug sem a reprodução "antes" na Evidência:** skill `reproduzir`. O teste é rodado pelo `verificador` com `deve falhar`. Se passar ou a falha for inválida → pausa de exceção.
2. **Correção:** implemente só o que está em **Decisões**, seguindo as skills e regras do repositório (CLAUDE.md, skills do time).
3. **Loop de verificação:** chame o agente `perro:verificador` com os arquivos tocados e `deve passar`.
   - **verde** → passo 4.
   - **vermelho** → corrija a causa apontada e verifique de novo. No máximo **3 rodadas**; na quarta, pausa de exceção com o histórico das tentativas.
   - **falha inválida** ou **não executado** → pausa de exceção. Não troque o comando nem pule o teste.
   - Registre cada rodada em **Evidência**, uma linha por rodada.
4. **Revisão:** skill `revisao` (revisor e verificador em paralelo) → **pausa 2**. Corrija só o que o usuário escolher, volte ao passo 3 e revise de novo só os pontos afetados.

## Limpeza de contexto

Cada turno relê a conversa inteira; uma sessão longa custa mais a cada passo. O estado vive no documento da task, então a conversa pode ser descartada nos pontos certos. Você não executa `/clear`: você prepara o checkpoint e pede ao usuário.

**Pontos de limpeza** (sempre entre etapas, nunca no meio de uma):

- depois da pausa 1, com as Decisões registradas: **sempre** peça;
- depois de um commit, se a task continuar com outro bloco;
- antes da revisão, se a implementação tiver sido longa;
- em qualquer ponto de limpeza, quando o hook avisar que o contexto passou do limite (`[perro] Contexto atual`).

**Checkpoint**, antes de pedir:

1. O documento está em dia: **Fase atual**, Decisões, Evidência (incluindo as rodadas do loop) e Deixado de fora.
2. Escreva no campo **Próximo passo** do topo o que fazer ao voltar, de forma que se sustente sozinho (ex.: "loop de verificação, rodada 2 de 3: corrigir falha em `TaxaTest::liquido`"). Ao retomar e concluir esse passo, volte o campo para `—`.
3. Peça em uma linha: "Checkpoint salvo. Digite `/clear` e depois `segue`."

Ao voltar do `/clear`, o hook reinjeta esta skill e o resumo da task, com o Próximo passo. Retome por ele sem pedir que o usuário reexplique.

## Subagentes

| Agente | Quando | Pedido |
|---|---|---|
| `perro:investigador` | Pela `investigar` (modo bug) e pela `analise` (modo mapa) | Autossuficiente: ele não vê esta conversa |
| `perro:verificador` | Reprodução, loop de verificação e revisão | Escopo, expectativa (`deve falhar` / `deve passar`) e comandos, se já souber |
| `perro:revisor` | Pela `revisao` | Só o diff e o contrato da task, nunca a conversa |

Quando um agente rodar em background, avise o usuário em uma linha e siga com o que não depende dele. Confira no código os pontos que sustentam uma decisão antes de usá-los: o relatório volta confiante mesmo quando erra.

## Nunca

- Pular uma pausa, ou tratar uma aprovação antiga como aprovação da etapa atual.
- Implementar o que não está em Decisões. Mudança de rumo vira pergunta e, aprovada, `(ajuste AAAA-MM-DD)` em Decisões.
- Dar a task por concluída sem a Evidência das verificações.
