---
name: revisao
description: Revisa um bloco de implementação concluído antes do commit, verificando erros, aderência ao contexto da task e testes, e ao final pede permissão para usar a skill commit. Use ao terminar um bloco de implementação, quando o usuário pedir para revisar o que foi feito, ou ao invocar /revisao.
---

# Revisão

Revise o bloco como um revisor cético, não como quem o escreveu. Esta skill não altera código: ela aponta, e só corrige com aprovação.

## Antes de começar

- Leia `~/Documents/projects/perro/memoria/padroes.md` e aplique cada padrão na revisão.
- Se existir `.harness/tasks/<ID>.md` (ID = prefixo da branch), leia Objetivo, Critérios de aceite, Decisões e Deixado de fora. As **Decisões** são a spec desta revisão.
- Delimite o bloco: `git status`, `git diff`, `git diff --cached` e os arquivos novos não rastreados. Se não houver mudanças, diga isso e pare.

## Revisão independente

Chame o agente `perro:revisor` em background, antes da sua própria revisão. Passe só o que um revisor de fora teria: a lista de arquivos do bloco, como obter o diff (ex.: `git diff` e `git diff --cached`), e o texto de Objetivo, Critérios de aceite, Decisões e Deixado de fora. Não passe a conversa, o raciocínio da implementação nem a sua opinião sobre o código.

Enquanto ele roda, faça a sua revisão abaixo sem esperar. Ao final, junte os dois: confirme no código cada achado do revisor antes de aceitá-lo e marque com `(revisor)` os que só ele encontrou. Só descarte um achado dele com prova no código (`arquivo:linha` que mostra por que não procede), e liste os descartados na resposta, cada um com o motivo, para o usuário poder reverter.

Em blocos triviais (só texto, configuração ou um ajuste de poucas linhas), dispense o revisor e diga isso na resposta.

## O que revisar

### 1. Erros
- Bugs e casos de borda: vazio, nulo, duplicado, concorrência, falha no meio do fluxo.
- Tratamento de erro: falha silenciosa, detalhe interno exposto ao usuário.
- Segurança: escopo por empresa/tenant, sanitização, secrets ou PII em código e logs.
- Sobras: debug, stub provisório, código morto, arquivos temporários.

### 2. Contexto
- Implementou o que foi decidido? Liste cada item de **Decisões** como feito, parcial ou não feito.
- Cada mudança vem do Objetivo, dos Critérios ou das Decisões da task? Aponte o que foi feito sem ter sido pedido: código que ninguém pediu é defeito.
- A regra alterada tem cópias que ficaram com a lógica antiga (mesma condição escrita em `templates/`, outra tela do mesmo fluxo, front e back)? Busque pela condição, não só pelo nome. Uma cópia no mesmo fluxo é erro do bloco: corrija ou pergunte (defeito em código que já existia antes da task: só pergunte); não a mande para Deixado de fora sem o usuário decidir (retro fin-23957: a cópia em borderôs foi achada pelo revisor, ficou de fora e voltou pela revisora do PR).
- Contratos entre camadas (backend ↔ front, API) batem com o que foi combinado?
- As regras do projeto (CLAUDE.md, skills do repositório) e os padrões de `padroes.md` foram seguidos? Ex.: fragmentação desnecessária de arquivos.

### 3. Testes
- Cada regra nova ou alterada tem teste? Aponte testes de baixo valor (lógica trivial).
- Rode os testes, o lint e a checagem de tipos dos arquivos tocados pelo agente `perro:verificador` em modo `amplo` (com os comandos do projeto, CLAUDE.md e skill de testes), em paralelo com o revisor. Se houver falha, siga a verificação ampla → focada → ampla da skill `fluxo`. Não rode a suíte inteira sem pedido.
- Registre o comando e o resultado. O que não foi rodado vai como "não verificado".
- **Em bug:** a Evidência precisa ter a reprodução "antes" (skill `reproduzir`) falhando. Rode o mesmo teste e confirme que agora passa. Sem o "antes", e sem motivo registrado em Deixado de fora, o veredito é **Ajustes necessários**.

## Formato da resposta

### Bloco revisado
Arquivos e resumo em uma linha.

### Erros
Cada achado com `arquivo:linha`, severidade (Alta, Média ou Baixa) e sugestão. Se não houver, "Nenhum".

### Contexto
Desvios de escopo, contrato ou padrão. Se não houver, "Nenhum".

### Testes
Comandos rodados com resultado; lacunas de cobertura; o que ficou sem verificar.

### Veredito
**Pronto para commit** ou **Ajustes necessários**, com uma frase de justificativa.

## Depois da revisão

- **Ajustes necessários:** liste o que bloqueia e pergunte se deve corrigir. Corrija só o aprovado e revise de novo os pontos afetados. Não ofereça commit enquanto houver bloqueio.
- **Registre no documento da task**, se existir: em **Evidência**, a linha `AAAA-MM-DD — revisão: <veredito>` (o hook `proteger-git` procura por ela antes do commit), a data e cada comando rodado com o resultado (e o que ficou "não verificado"); em bug, a linha `AAAA-MM-DD — reprodução (depois): <comando> → passou`, logo abaixo do "antes"; em **Deixado de fora**, os achados que o usuário decidiu não corrigir, com o motivo. Mude a **Fase atual** para `revisao`.
- **Pronto para commit:** pergunte "Posso usar a skill commit para commitar este bloco?". Só acione a skill `commit` com um sim explícito. Sem resposta clara, não commite.
