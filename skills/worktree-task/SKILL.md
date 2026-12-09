---
name: worktree-task
description: Abre, cria, lista ou remove o worktree de uma task do perro, usando os scripts da skill worktree do repositório. Use quando o usuário quiser trabalhar numa task em worktree (em paralelo com outra branch), abrir no VS Code ou no Claude o worktree de uma task, listar os worktrees com a fase de cada task, remover o worktree de uma task concluída, ou invocar /worktree-task.
---

# Worktree da task

Entrada: ação e task. `/worktree-task <ID ou número>` abre; `nova <número>`, `listar` e `remover <ID>` fazem o resto. O ID segue a skill `task` (`fin-<número>`, minúsculas).

## Pré-requisitos

- **Principal:** o checkout principal do repositório, onde fica o `.harness/` compartilhado: `git rev-parse --path-format=absolute --git-common-dir`; se o resultado não terminar em `.git` (submódulo), o principal vem de `git config -f <common-dir>/config --get core.worktree`, relativo ao common dir.
- **Scripts:** `<principal>/.agents/skills/worktree/scripts/criar.sh` e `remover.sh`. Leia a skill `worktree` do repositório antes do primeiro uso. Se os scripts não existirem, pare e avise: este fluxo só vale para repositórios com essa skill.
- **Documento:** sempre `<principal>/.harness/tasks/<ID>.md`, também dentro do worktree; os hooks do perro já o acham por lá. Nunca crie `.harness/` dentro do worktree.
- **Branch em worktree:** `<ID>-<slug>`, com `-` em vez de `/`, porque o `criar.sh` usa o nome da branch como nome do worktree e host `<nome>.localhost` e recusa `/`. O slug segue as regras da skill `task`.

## Abrir

1. Procure o worktree da task em `git worktree list --porcelain`: a linha `branch refs/heads/<ID>-…` ou `<ID>/…`. Se existir, vá ao passo 4.
2. Procure a branch da task (local e remota, ignorando a caixa):
   - `<ID>-<slug>`: rode `criar.sh <ID>-<slug>`; o script reusa a branch.
   - `<ID>/<slug>` (padrão do checkout principal): o `criar.sh` não aceita. Pare e explique; renomear a branch quebra o PR aberto, então a sugestão é seguir no checkout principal.
   - Nenhuma: sugira `nova`.
3. Se a branch estiver em checkout no principal, o git recusa o worktree. Pergunte antes de trocar a branch do principal; se ele tiver alterações não commitadas, pare.
4. Grave no topo do documento o campo `- **Worktree:** <caminho>`, logo depois de **Branch** (atualize se já existir).
5. Responda com o caminho e os comandos, em blocos separados para copiar:
   - VS Code: `code <caminho>`
   - Claude: `cd <caminho> && claude`. O transcript fica no diretório em que o Claude abriu, então `--continue` e `--resume` precisam rodar a partir desse mesmo diretório.
   - Comandos do projeto no container: acrescente `-w <caminho no container>` ao `docker exec` (o tinystack monta o worktree em `/tiny/<repo>/.claude/worktrees/<nome>`), senão eles rodam no checkout principal.
   - Navegador: só quando pedirem, siga o `reference/navegador.md` da skill `worktree`.

## Nova

1. Rode a skill `task` no modo worktree: ela busca a issue e escreve o documento no principal, e o passo 2 dela muda para `criar.sh <ID>-<slug>` em vez de criar a branch e fazer checkout.
2. Siga os passos 4 e 5 de **Abrir**.

## Listar

Para cada worktree em `git worktree list --porcelain` dentro de `<principal>/.claude/worktrees/`, mostre numa tabela: nome, branch, ID, **Fase atual** e **PR** do documento (`—` se não houver documento), alterações (`git -C <caminho> status --porcelain` vazio ou não) e a sessão do Claude mais recente. As sessões ficam em `~/.claude/projects/<caminho com / e . trocados por ->/*.jsonl`; use o arquivo modificado por último. Mostre o comando `cd <caminho> && claude --resume <sessão>`.

## Remover

1. Ache o worktree pela branch, como no passo 1 de **Abrir**. Se a **Fase atual** não for `concluida`, pergunte se deve remover mesmo assim.
2. Com alterações não commitadas, pare e mostre o `git status`: o `remover.sh` não força e o usuário decide se commita ou descarta.
3. Rode `remover.sh <caminho>` e remova o campo **Worktree** do documento.
4. A branch continua. Só apague com `git branch -d <branch>` se o usuário pedir; nunca `-D`.
