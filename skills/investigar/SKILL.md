---
name: investigar
description: Investiga um bug antes da análise e da correção. Parte do sintoma, levanta fatos no código e no histórico do git, monta hipóteses de causa e procura casos irmãos (o mesmo defeito em outros lugares), registrando tudo como evidência no documento da task. Use quando a tarefa for um bug e for preciso entender a causa, buscar evidências, achar onde mais o defeito aparece, quando a skill analise pedir a investigação, ou ao invocar /investigar.
---

# Investigar

Levante a evidência de um bug: o que acontece, onde, desde quando, por quê e onde mais. Esta skill não corrige nada e não edita código. Ela entrega fatos, hipóteses e casos irmãos para a `/analise` decidir.

A task é hipótese: o que a issue diz só vira fato depois de confirmado no código, no histórico ou na execução.

## Antes de começar

- Leia `~/Documents/projects/perro/memoria/padroes.md`. Os padrões sobre busca valem aqui: só afirme "não há outros usos" se a busca rodou sem erro e cobriu todos os diretórios relevantes.
- Se existir `.harness/tasks/<ID>.md` (ID = prefixo da branch), leia o topo, Problema (principalmente **Como reproduzir**), Contexto relevante, Lacunas e o que já houver em Fatos observados, Causa raiz e Casos irmãos. Não refaça o que já está registrado; complete.
- Sem documento, use o que o usuário descreveu e pergunte só o que impede começar (ex.: mensagem de erro, tela ou fluxo).

## Processo

### 1. Sintoma

Separe o que foi relatado (issue, usuário) do que você já sabe. Identifique as âncoras de busca: mensagem de erro, rota, tela, comando, nome de campo, valor errado.

### 2. Localizar

A partir das âncoras, ache o ponto de entrada e siga o fluxo até onde o valor ou o comportamento fica errado. Leia o código antes de concluir; nome de arquivo não é prova.

Cada fato é registrado com `arquivo:linha`. O que não foi verificado leva `(inferido)` e não entra em Fatos observados.

### 3. Histórico

Descubra desde quando o comportamento existe e qual era a intenção de quem escreveu:

- `git blame -L <ini>,<fim> <arquivo>`: o commit das linhas suspeitas.
- `git log -L <ini>,<fim>:<arquivo>`: a evolução do trecho.
- `git log -S '<trecho>' --oneline`: quando um trecho entrou ou saiu do código; `-G '<regex>'` para mudanças em linhas que casam com um padrão.
- `gh pr list --state merged --search <sha>`: o PR de origem, para ler a intenção e a discussão.

Responda: é regressão (funcionava e um commit quebrou) ou sempre foi assim? Se for regressão, qual commit e qual PR.

### 4. Hipóteses

Para cada hipótese de causa, da mais para a menos provável:

- **Hipótese:** <causa provável>
- **A favor:** <fatos, com `arquivo:linha` ou commit>
- **Contra:** <o que enfraquece>
- **Como confirmar:** <teste existente, execução local, passo de reprodução>

Pergunte "por quê?" até chegar a uma causa que, corrigida, impede o problema de voltar. Se der para confirmar sem editar código (rodar um teste existente, um comando local, ler um dado de desenvolvimento), confirme e registre o comando e o resultado. Não escreva teste novo nem altere código nesta etapa.

### 5. Casos irmãos

Corrigir o caso relatado e esquecer os irmãos é o erro que esta etapa evita.

1. **Descreva o defeito como padrão**, não como a linha específica. Ex.: "consulta de títulos sem filtro de empresa", "taxa calculada sobre o valor bruto".
2. **Busque o padrão** por vários caminhos, o que fizer sentido:
   - outros chamadores da mesma função, método ou query;
   - o mesmo trecho copiado (busque um fragmento característico);
   - módulos paralelos que fazem a mesma coisa (outro gateway, outro tipo de documento, outra tela);
   - correções anteriores do mesmo tipo: `git log -S` ou `-G` do padrão corrigido; se alguém já corrigiu em um lugar, os outros lugares podem ter ficado para trás.
3. **Confira a cobertura:** os diretórios buscados existem (`ls`)? A busca terminou sem erro? Se não, diga que a busca foi incompleta em vez de afirmar ausência.
4. **Classifique cada ocorrência:**
   - **Mesmo defeito:** acontece o mesmo problema.
   - **Mesmo padrão, mas seguro:** com o motivo (ex.: o filtro é aplicado antes).
   - **Não confirmado:** precisa de mais verificação; diga qual.

Se a busca ocupar muito contexto (dezenas de ocorrências), resuma por grupo e liste só as do tipo **Mesmo defeito** e **Não confirmado** uma a uma.

## Formato da resposta

### Sintoma
Relatado × observado, em poucas linhas.

### Fatos observados
Lista com `arquivo:linha`, commit ou comando e resultado.

### Histórico
Regressão ou comportamento antigo; commit e PR de origem, se houver.

### Hipóteses
No formato do passo 4, com o status de cada uma: **confirmada**, **descartada** ou **em aberto**.

### Casos irmãos
- **Padrão buscado:** <descrição>
- **Buscas:** cada comando ou critério, e onde buscou.

| Local | Classificação | Observação |
|---|---|---|

### Lacunas
O que não foi possível verificar e o que destravaria (ex.: log de produção, dado de um cliente, acesso).

### Confiança
Alta, Média ou Baixa na causa principal, com uma frase de justificativa.

## Registrar no documento da task

Se existir o documento, registre a evidência sem esperar aprovação: são observações, não decisões. Substitua o marcador `_Pendente: ..._`; se a seção já tiver conteúdo, acrescente abaixo com a data em vez de apagar.

- **Fatos observados:** os fatos, com `arquivo:linha`, commits e comandos. Nada `(inferido)`.
- **Causa raiz:** só se uma hipótese foi **confirmada**: a causa e como foi confirmada. Senão, escreva `Hipótese principal (não confirmada): <hipótese>` e mantenha a seção para a análise.
- **Casos irmãos:** o padrão buscado, as buscas feitas e a tabela, com a coluna **Entra na correção?** marcada como `a decidir`. A decisão é da `/analise`, com o usuário.

Não mexa em Decisões, Deixado de fora nem na **Fase atual**. Não copie dados de clientes, e-mails, documentos ou tokens; substitua por `[removido]`.

## Depois da investigação

Responda em poucas linhas: causa principal e confiança, quantos casos irmãos do tipo **Mesmo defeito** e o que ficou em Lacunas. Sugira rodar `/analise` em seguida, que usa esta evidência para propor a correção e perguntar quais irmãos entram.
