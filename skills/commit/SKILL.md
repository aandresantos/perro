---
name: commit
description: Cria um commit local do bloco implementado, com mensagem baseada no diff e no contexto da task (.harness/tasks/<ID>.md). Use quando o usuário pedir para commitar ou salvar o progresso no git, quando a skill revisao receber permissão para commitar, ou ao invocar /commit.
---

# Commit

Commita o bloco implementado com uma mensagem de uma linha que explique o que mudou.

## 1. Reunir o contexto

1. O ID da task é o prefixo da branch atual (ex. `fin-23700/ajusta-calculo` → `fin-23700`).
2. Se existir `.harness/tasks/<ID>.md`, leia o Objetivo e as Decisões.
3. Rode `git status`, `git diff`, `git diff --cached` e `git log --oneline -10` para ver as mudanças e a convenção de mensagens do repositório.

Se a branch atual for a padrão do repositório (`master`/`main`), pare e avise: não se commita direto nela.

4. Confira na **Evidência** da task uma rodada de verificação (testes, lint e tipos da área) posterior à última edição de código. Se não houver, ou se a última falhou, chame o agente `perro:verificador` nas áreas do diff antes de montar a prévia e registre a rodada na Evidência. Não peça confirmação de commit sem essa rodada.

## 2. Definir o que entra

- Entram só os arquivos do bloco implementado, incluindo os gerados por codegen junto com a sua origem.
- Nunca entram: `.harness/`, `.env`, arquivos com secrets, artefatos temporários ou de debug.
- Se houver mudanças sem relação com o bloco, liste-as e pergunte se entram, ficam de fora ou vão em outro commit.
- Adicione os arquivos pelo nome. Nunca use `git add -A` ou `git add .`.

## 3. Escrever a mensagem

- **Uma única linha** explicando o que foi feito, com 60 a 85 caracteres (conte antes de propor). Siga a convenção do `git log` (ex. `feat: ...`, `fix: ...`) e o idioma dos commits recentes.
- Sem corpo, sem linhas em branco extras e sem tópicos.
- Sem dados de clientes, tokens, URLs internas ou trechos de código.
- Nunca inclua `Co-Authored-By` nem outras linhas de atribuição, mesmo que o ambiente sugira.

Se não houver na Evidência uma linha `revisão:` posterior à última edição de código, ou algum teste falhou, diga isso na prévia.

## 4. Confirmar

Mostre e aguarde confirmação:

```
Branch: <branch>
Arquivos:
  <arquivo>
Mensagem:
  <linha única, 60 a 85 caracteres>
```

Se o usuário ajustar a mensagem ou os arquivos, use a versão dele.

## 5. Commitar

- `git add <arquivos>` e `git commit -F -` com a mensagem via heredoc.
- Nunca use `--amend`, `--no-verify`, rebase ou push.
- O hook `proteger-git` do perro valida as regras mecânicas (branch, `add` em massa, `--amend`, `--no-verify`, tamanho e linha única da mensagem, `Co-Authored-By`) e pede confirmação de todo commit. Se ele negar, corrija o motivo apontado; não tente contornar.
- Se um hook do repositório falhar, mostre a saída, corrija se o problema for do bloco e crie um commit novo.

## 6. Registrar localmente

Se existir `.harness/tasks/<ID>.md`, adicione `- <hash curto> <mensagem>` à seção `## Commits` (crie se não existir).
Se o documento tiver o campo **Task-mãe**, atualize na seção `## Etapas` do documento da mãe a coluna Fase da linha desta etapa com a Fase atual dela.

Responda em uma linha: hash e mensagem do commit. Sugira `/status` se o bloco fechar uma etapa da task.
