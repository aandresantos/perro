---
name: pr
description: Cria o Pull Request da implementação da branch atual com o template do time — título padronizado, labels, contexto, testes executados e espaço para vídeos. Use quando o usuário pedir para abrir, criar ou preparar o PR, ou invocar /pr.
---

# PR

Cria o Pull Request da branch atual com `gh`.

## 1. Pré-checagens

1. Se houver alterações não commitadas, pare e pergunte o que fazer.
2. Se já existir um PR aberto para esta branch (`gh pr view`), mostre o link e pergunte se deve atualizar título, labels e descrição em vez de criar outro.
   - Para atualizar um PR existente (título, corpo ou base), use `gh api -X PATCH repos/<dono>/<repo>/pulls/<número> -f title=... -F body=@<arquivo> -f base=...`; o `gh pr edit` falha neste repositório por causa do Projects (classic) (retros fin-23957 e fin-25050).
3. Identifique a branch base (branch padrão do repositório, salvo se o usuário indicar outra).

## 2. Reunir contexto

- **ID e número da issue:** prefixo do nome da branch (ex. `fin-23700/...` → ID `fin-23700`, issue `#23700`).
- **Documento da issue:** `.harness/tasks/<ID>.md`, se existir. Use Problema, Objetivo, Decisões, Evidência, Deixado de fora e Histórico de status. Os cenários de **Como isso foi testado?** saem da Evidência.
- **Mudanças reais:** `git log <base>..HEAD` e `git diff <base>...HEAD --stat`, lendo os arquivos alterados quando precisar entender o que mudou.
- **Issue no GitHub:** `gh issue view <número> --json title,url,state,body`; confirme que existe e veja se há issues ou PRs relacionados.

A descrição do PR deve refletir o que está no diff. Se o documento da issue disser algo que o código não fez, siga o código e avise o usuário.

## 3. Título

Formato:

```
[Financeiro] <título da issue>
```

Exemplo, para a issue `[OCD] Direcionar usuários com OCD direto para o Internet Banking no menu e atalho`:

```
[Financeiro] [OCD] Direcionar usuários com OCD direto para o Internet Banking no menu e atalho
```

- **`[Financeiro]`:** sempre, na frente.
- **Título da issue:** exatamente como está no GitHub (`gh issue view <número> --json title`), sem reescrever, traduzir, abreviar nem remover tags como `[OCD]`.
- Sem emojis, sem tipo (`feat`, `fix`...) e sem módulo adicional.

## 4. Labels

- `Financeiro`: sempre.
- `Conta Digital`: **somente** quando o usuário disser que é de Conta Digital. Não deduza pelo código.

Confira com `gh label list` se as labels existem. Se alguma não existir, avise; não crie labels.

## 5. Descrição

Use exatamente este template:

```markdown
### 🚀 O que está incluído neste PR?

- <mudança> — `<arquivo ou módulo>`

---

### 📊 Como isso foi testado?

- <cenário testado>

| <Cenário 1>                | <Cenário 2>                | <Cenário 3>                |
| -------------------------- | -------------------------- | -------------------------- |
| <!-- cole o vídeo aqui --> | <!-- cole o vídeo aqui --> | <!-- cole o vídeo aqui --> |

---

### 📝 Checklist de validação

- [ ] Testes unitários cobrem a nova feature
- [ ] Testado manualmente em ambiente local
- [ ] Lint aprovado

---

### 🔗 Links relacionados

- Closes #<número>
- `Issue`: <link da issue>
```

Como preencher:

- **O que está incluído:** um bullet por mudança relevante, citando onde foi feita. Agrupe mudanças pequenas do mesmo arquivo. Nada de detalhes de implementação que não ajudem o revisor.
- **Como foi testado:** liste só cenários que foram de fato testados — na sessão, no Plano de validação aprovado ou informados pelo usuário. Se não souber o que foi testado, pergunte. Nunca invente cenários.
- **Tabela de vídeos:** uma coluna por cenário que tem demonstração visual, com o nome curto do cenário no cabeçalho. Se a Evidência tiver um **Roteiro de teste na UI**, use os cenários dele, na mesma ordem e com os mesmos nomes. Deixe as células com o comentário `<!-- cole o vídeo aqui -->`, que não aparece no PR renderizado.
- **Checklist:** marque `[x]` apenas no que foi verificado:
  - _Testes unitários_ e _Lint_: rode os scripts de teste e lint do projeto. Marque se passarem. Se falharem, pare e mostre o erro antes de criar o PR.
  - _Testado manualmente_: marque apenas se o usuário confirmou.
- **Closes:** sempre `Closes #<número>` da issue da branch, para o GitHub vincular e fechar a issue no merge e o workflow `projects-pr` sincronizar o Project. Se o PR só avança a issue sem concluí-la, use `Refs #<número>`.
- **Issue:** link da issue; inclua também issues relacionadas, se houver.

Nunca inclua dados de clientes, tokens, credenciais ou URLs de ambientes internos na descrição.

## 6. Confirmar

Mostre título, labels, branch base e descrição completa. Aguarde confirmação. Se o usuário ajustar algo, use a versão dele.

## 7. Criar

1. Se a branch não existir no remoto, faça `git push -u origin <branch>`. Nunca use `--force`.
2. Salve a descrição em `.harness/tasks/<ID>-pr.md` e crie o PR como **draft**, para os vídeos serem adicionados antes da revisão:

```bash
gh pr create --draft --base <base> --title "<título>" --body-file .harness/tasks/<ID>-pr.md --label "Financeiro"
```

Acrescente `--label "Conta Digital"` quando aplicável.

## 8. Finalizar

- Registre o link do PR no documento `.harness/tasks/<ID>.md`, no campo **PR** do topo (crie o campo se não existir), e mude a **Fase atual** para `pr`.
- Se o documento tiver o campo **Task-mãe**, atualize na seção `## Etapas` do documento da mãe a linha desta etapa: Fase `pr` e o link do PR. O PR é só da etapa: `Closes` aponta a issue da etapa, e a issue da mãe vai em "Links relacionados".
- Responda em poucas linhas: link do PR e lembrete para colar os vídeos e marcar como "Ready for review" (`gh pr ready`).
- Sugira `/status` para avisar na issue que o PR foi aberto.
