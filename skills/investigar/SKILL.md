---
name: investigar
description: Investiga um bug antes da análise e da correção. Delega ao agente investigador (em background) a busca de fatos no código e no histórico do git, as hipóteses de causa e os casos irmãos (o mesmo defeito em outros lugares), confere o resultado e registra a evidência no documento da task. Use quando a tarefa for um bug e for preciso entender a causa, buscar evidências, achar onde mais o defeito aparece, quando a skill analise pedir a investigação, ou ao invocar /investigar.
---

# Investigar

Levante a evidência de um bug: o que acontece, onde, desde quando, por quê e onde mais. Esta skill não corrige nada e não edita código. Ela entrega fatos, hipóteses e casos irmãos para a `/analise` decidir.

A exploração roda no agente `perro:investigador`, para que a leitura de código não ocupe a conversa principal. Aqui ficam só o pedido, a conferência e o registro.

## 1. Preparar o pedido

- Se existir `.harness/tasks/<ID>.md` (ID = prefixo da branch), leia o topo, Problema (principalmente **Como reproduzir**), Contexto relevante, Lacunas e o que já houver em Fatos observados, Causa raiz e Casos irmãos.
- Sem documento, use o que o usuário descreveu e pergunte só o que impede começar (ex.: mensagem de erro, tela ou fluxo).

## 2. Delegar

Chame o agente `perro:investigador` em background, com um pedido que se sustente sozinho (o agente não vê esta conversa):

- `Modo: bug`
- o sintoma relatado, o comportamento esperado e os passos de reprodução, sem dados de clientes;
- as âncoras conhecidas (mensagem de erro, rota, tela, campo);
- o que já está registrado no documento, para ele completar em vez de refazer;
- o que já foi descartado, se houver.

Avise o usuário em uma linha que a investigação está rodando e que ele pode seguir com outra coisa. Não faça a mesma busca na conversa principal enquanto o agente trabalha.

## 3. Conferir

O relatório volta no mesmo tom confiante, acertando ou errando. Antes de registrar:

- Abra os `arquivo:linha` que sustentam a causa principal e os casos do tipo **Mesmo defeito** e confirme que dizem o que o relatório diz.
- Se algo não bater, corrija ou rebaixe para **Não confirmado** e diga o que mudou.
- Se faltar algo que impede a análise, mande uma pergunta de continuação ao mesmo agente em vez de abrir outro.

## 4. Registrar no documento da task

Se existir o documento, registre a evidência sem esperar aprovação: são observações, não decisões. Substitua o marcador `_Pendente: ..._`; se a seção já tiver conteúdo, acrescente abaixo com a data em vez de apagar.

- **Fatos observados:** os fatos, com `arquivo:linha`, commits e comandos. Nada `(inferido)`.
- **Causa raiz:** só se uma hipótese foi **confirmada**: a causa e como foi confirmada. Senão, escreva `Hipótese principal (não confirmada): <hipótese>` e mantenha a seção para a análise.
- **Casos irmãos:** o padrão buscado, as buscas feitas e a tabela, com a coluna **Entra na correção?** marcada como `a decidir`. A decisão é da `/analise`, com o usuário.

Não mexa em Decisões, Deixado de fora nem na **Fase atual**. Não copie dados de clientes, e-mails, documentos ou tokens; substitua por `[removido]`.

## 5. Responder

Em poucas linhas: causa principal e confiança, quantos casos irmãos do tipo **Mesmo defeito**, o que a conferência ajustou e o que ficou em Lacunas. Sugira rodar `/analise` em seguida, que usa esta evidência para propor a correção e perguntar quais irmãos entram.
