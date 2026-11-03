---
name: status
description: Publica uma atualização de status como comentário na issue do GitHub da branch atual e, quando o usuário pedir, troca o Status da issue no Project (ex. para "In review"). Use quando o usuário quiser registrar, enviar ou atualizar o status, progresso ou andamento da issue/issue, mover a issue de coluna/status, ou invocar /status.
---

# Status

Publica um comentário de status na issue do GitHub e, se o usuário ordenar, troca o campo Status da issue no Project.

## 1. Identificar a issue

O ID é o prefixo do nome da branch atual (ex. `fin-23700/ajusta-calculo` → `fin-23700`); o número da issue é a parte numérica (`23700`).
Se o usuário informar outro ID ou número no pedido, use o informado.
Se a branch não seguir o padrão e nenhum ID for informado, pergunte.

## 2. Montar o texto

Formato:

```
**dia DD/MM** - <status>
```

Use a data de hoje, obtida com `date +%d/%m`.

**Se o usuário escreveu o status:** mantenha as palavras dele. Corrija apenas erros de digitação e pontuação. Não reescreva, não resuma, não acrescente informação.

**Se o usuário só invocou `/status`, sem texto:** proponha um rascunho com base no que foi feito nesta sessão e, se existir, em `.harness/tasks/<ID>.md`. Escreva em primeira pessoa, no mesmo tom do exemplo abaixo, em 1 a 3 frases: o que foi feito, onde está e qual o próximo passo.

Exemplo de tom:

```
**26/10**  - realizei o estudo da issue e consegui avançar no entendimento do que precisa ser implementado, já possuo um plano de ação e amanhã iniciarei a implementação
```

Nunca inclua dados de clientes, tokens, URLs internas ou trechos de código no status.

## 3. Troca de status (somente se ordenada)

O status é o campo `Status` do item da issue no GitHub Project (os estados `open`/`closed` da issue não são alterados por esta skill). Só troque quando o usuário pedir explicitamente (ex. "move para em revisão", "muda o status para done").
Nunca deduza a troca a partir do texto do comentário: "amanhã iniciarei a implementação" não é uma ordem para mudar o status.

Quando houver a ordem:

1. Obtenha o item da issue no Project e as opções do campo `Status`:
   - `gh issue view <número> --json projectItems` → projeto, id do item e status atual;
   - `gh project field-list <número-do-project> --owner olist --format json` → id do campo `Status` e das opções.
   Se a issue não estiver em nenhum Project, avise e não altere.
2. Relacione o pedido a um status válido, ignorando caixa e acentos.
   - Correspondência única: use-a.
   - Nenhuma ou mais de uma: mostre os status disponíveis e pergunte qual usar.
3. Se a issue já estiver no status pedido, avise e não altere.

Também é possível trocar só o status, sem comentário (ex. "/status move para em revisão"). Nesse caso, pule o passo 2.

## 4. Confirmar antes de publicar

O comentário e a troca de status ficam visíveis para o time. Mostre tudo junto e aguarde uma única confirmação:

```
Issue: #<número>
Comentário: dia DD/MM - <status>
Status: <atual> → <novo>
```

Omita as linhas que não se aplicam. Se o usuário ajustar algo, use a versão dele.

## 5. Publicar

1. Publique o comentário com `gh issue comment <número> --body-file <arquivo temporário>` (use arquivo para preservar a formatação).
2. Se houver troca de status, atualize o item com `gh project item-edit --id <item> --project-id <project> --field-id <campo> --single-select-option-id <opção>`. Isso exige o escopo `project` no token (`gh auth refresh -s project`); se faltar, diga isso e peça ao usuário para rodar o comando.

Se o `gh` não estiver disponível ou alguma etapa falhar, diga exatamente o que foi feito e o que falhou, e mostre o que o usuário precisa fazer manualmente.

## 6. Registrar localmente

Se existir `.harness/tasks/<ID>.md`:

- adicione o comentário publicado ao final, em uma seção `## Histórico de status` (crie a seção se não existir)
- se o status mudou, registre também: `dia DD/MM - status: <atual> → <novo>`
- atualize o campo **Status** no topo do documento

Responda em uma linha: o que foi publicado na issue `#<número>` (comentário, troca de status ou ambos).
