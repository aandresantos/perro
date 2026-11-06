---
name: reproduzir
description: Em bugs, escreve primeiro o teste que reproduz o defeito e prova que ele falha com o mesmo erro relatado, antes de qualquer correção, registrando o "antes" na Evidência da task. Use quando for começar a implementar a correção de um bug, quando as Decisões da análise pedirem o teste de reprodução, ou ao invocar /reproduzir.
---

# Reproduzir

Antes de corrigir um bug, prove o defeito com um teste que falha. Sem isso não há como saber se a correção atacou a causa. Esta skill só cria o teste e não toca no código de produção.

## Antes de começar

- Se existir `.harness/tasks/<ID>.md` (ID = prefixo da branch), leia Problema (principalmente **Como reproduzir**), Fatos observados, Causa raiz e Decisões.
- Se **Decisões** ainda estiver pendente, pare e sugira `/analise`: o teste de reprodução faz parte da implementação aprovada.
- Leia as regras de teste do projeto (CLAUDE.md, skill de testes do repositório) para saber o framework, a pasta e o comando de cada tipo de teste. Siga os padrões de `~/Documents/projects/perro/memoria/padroes.md` sobre testes.

## Processo

1. **Escolha o nível do teste:** o mais baixo onde a causa raiz se manifesta. Prefira unitário; vá para integração só se a causa estiver na combinação das peças. Se já existir teste da área, acrescente o caso ao arquivo existente em vez de criar outro.
2. **Escreva o teste afirmando o comportamento esperado**, e não o comportamento atual. O nome descreve o esperado (ex.: "calcula a taxa sobre o valor líquido"). Use só dados fictícios.
3. **Rode só esse teste** pelo agente `perro:verificador`, em modo `focado`, com a expectativa `deve falhar` e o sintoma relatado. Ele devolve só o resultado, sem a saída inteira. Se o agente não estiver disponível, rode direto com o comando do projeto.
4. **Valide a falha:**
   - Ela vale se o teste falha na asserção e o valor ou erro obtido é o mesmo sintoma relatado.
   - Não vale falha de setup, import, fixture ou sintaxe. Nesse caso, ajuste o teste e rode de novo.
   - Se o teste **passa**, a hipótese está errada ou o teste não chega à causa. Pare, conte ao usuário e sugira voltar para `/investigar`. Não corrija nada.
5. **Se não der para reproduzir em teste automatizado** (dependência externa, infraestrutura, dado que só existe em produção), explique o motivo, proponha a melhor alternativa (passo manual, comando local) e pergunte ao usuário como seguir.

## Registrar no documento da task

Em **Evidência** (substitua o marcador `_Pendente: ..._` ou acrescente abaixo):

```markdown
- AAAA-MM-DD — reprodução (antes): `<comando>` → falhou: <mensagem ou valor obtido × esperado, resumido>. Teste: `<arquivo>::<nome do teste>`
```

Se a reprodução automatizada não foi possível e o usuário aceitou seguir assim, registre em **Deixado de fora**: "Teste de reprodução: <motivo>". Não mude a **Fase atual**, que continua `implementacao`.

## Roteiro de teste na UI

Sempre termine com o passo a passo para o usuário reproduzir o bug na interface e, depois da correção, conferir que foi resolvido. É esse roteiro que vira os cenários e os vídeos do PR.

Monte a partir de **Como reproduzir** e do código (rotas, telas, componentes, permissões e flags que o fluxo exige). Confirme no código o caminho de navegação e os nomes de tela e botão; o que não conseguir confirmar leva `(inferido)`.

```markdown
### Roteiro de teste na UI

**Pré-condições:** <conta ou empresa de teste, permissão, flag, dado necessário — só dados fictícios>

**Cenário 1 — <nome curto, ex.: "taxa em pedido com desconto">**
1. <menu > tela>
2. <ação, com os valores a usar>
3. **Hoje (com o bug):** <o que aparece>
4. **Esperado (após a correção):** <o que deve aparecer>

**Cenário 2 — <caso de borda ou caso irmão que entrou na correção>**
...
```

- Um cenário para o caso relatado e um para cada caso de borda ou caso irmão aprovado que tenha efeito visível.
- Se o bug não tiver UI (job, webhook, API), diga isso e dê o caminho manual equivalente (comando local, chamada ao endpoint local, onde olhar o resultado).
- Registre o roteiro no documento da task, em **Evidência**, logo abaixo da linha da reprodução.

## Depois

Responda em poucas linhas: o teste criado, o comando e a falha obtida. Em seguida, mostre o **Roteiro de teste na UI** completo. Depois, implemente a correção conforme as Decisões. Ao terminar, o mesmo teste precisa passar; a `/revisao` registra o "depois".
