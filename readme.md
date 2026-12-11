<!-- LOGO: substitua o caminho abaixo pela sua logo (ex. assets/logo.png) -->
<p align="center">
  <img src="https://private-user-images.githubusercontent.com/82060320/685357384-b3ae0dc3-d88b-4440-a5e3-e0257219ef6a.png?jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3OTMwNDk1NTQsIm5iZiI6MTc5MzA0OTI1NCwicGF0aCI6Ii84MjA2MDMyMC82ODUzNTczODQtYjNhZTBkYzMtZDg4Yi00NDQwLWE1ZTMtZTAyNTcyMTllZjZhLnBuZz9YLUFtei1BbGdvcml0aG09QVdTNC1ITUFDLVNIQTI1NiZYLUFtei1DcmVkZW50aWFsPUFLSUFWQ09EWUxTQTUzUFFLNFpBJTJGMjAyNjEwMjYlMkZ1cy1lYXN0LTElMkZzMyUyRmF3czRfcmVxdWVzdCZYLUFtei1EYXRlPTIwMjYxMDI2VDIxMTQxNFomWC1BbXotRXhwaXJlcz0zMDAmWC1BbXotU2lnbmF0dXJlPTk5NTRlODgzYzBjMjliZGRjNTJiMDFhNzcyYWZhNjEzYjQwNWNlMmFjN2MxODE1OTJjNmI4NzVkYWZlMTdiY2ImWC1BbXotU2lnbmVkSGVhZGVycz1ob3N0JnJlc3BvbnNlLWNvbnRlbnQtdHlwZT1pbWFnZSUyRnBuZyJ9.rs2FGFBzCtQaAZt5RrpYZ4H6q4t-0q51GIlRfCTYYSM" alt="perro" width="160" />
</p>

<h1 align="center">perro</h1>

<p align="center">
  <strong>Harness para Claude Code que organiza o workflow de trabalho:<br/>da issue no GitHub até a análise, com padrões que evoluem a cada correção.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude_Code-plugin-D97757?style=flat-square" alt="Claude Code plugin" />
  <img src="https://img.shields.io/badge/versão-0.1.0-blue?style=flat-square" alt="versão" />
  <img src="https://img.shields.io/badge/GitHub-gh_CLI-181717?style=flat-square" alt="GitHub gh CLI" />
</p>

<p align="center">
  <a href="#-instalação">Instalação</a> •
  <a href="#-skills">Skills</a> •
  <a href="#-fluxo-de-trabalho">Fluxo</a> •
  <a href="#-desenvolvimento">Desenvolvimento</a> •
  <a href="#-como-contribuir">Contribuir</a>
</p>

---

## ✨ O que é

O **perro** é um plugin de Claude Code com skills para o dia a dia de desenvolvimento:

- inicia o trabalho em uma issue do GitHub criando a branch e um documento de contexto
- analisa a tarefa antes de implementar, com hipóteses, riscos e plano de validação
- publica o status como comentário na issue e move o Status no Project
- memoriza as suas correções como padrões, que passam a guiar as próximas análises

A ideia central: **o harness aprende com o seu jeito de trabalhar.** Cada diferença entre o que o agente fez e o que você esperava pode virar um padrão.

Onde o harness está e aonde queremos chegar, em degraus, atividades e níveis: [roadmap.md](roadmap.md).

---

## 🧰 Skills

| Comando | O que faz |
|---|---|
| `/task 23700` | Busca a issue no GitHub, cria a branch `fin-23700/<slug>` e gera `.harness/tasks/fin-23700.md` com problema, objetivo, critérios e lacunas |
| `/investigar` | Em bugs: levanta fatos no código e no git (blame, `log -S`, PR de origem), monta hipóteses e busca casos irmãos; grava a evidência no documento da task |
| `/fluxo 23700` | Orquestrador: conduz a task da issue ao PR, encadeando skills e agentes e parando só na rodada de decisão, nos achados da revisão e no commit/PR |
| `/analise` | Analisa a tarefa antes de codar: tipo, impacto, hipóteses (bugs), alternativas, plano de validação e nível de confiança; termina numa rodada de decisão (perguntas fechadas com recomendação, logs e métricas sempre) em que um "sim" aceita tudo |
| `/status <texto>` | Publica `dia DD/MM - <texto>` como comentário na issue e, se você pedir, troca o Status no Project |
| `/bom-dia` | Resumo de início do dia: interações novas nos seus PRs e cards, revisões pedidas a você e PRs do time em "To review" para pegar, com a ordem sugerida. A rotina `skills/bom-dia/rotina/instalar.sh <pasta>` abre o resumo sozinha num terminal no primeiro uso de cada dia útil (login ou volta da suspensão) |
| `/retro` | Em sessão limpa, ao fim da task: o agente `retrospectivo` lê as sessões; a retro classifica cada falha (hook, skill, padrão ou recusada), propõe, aplica o aprovado e fecha a task |
| `/memorizar` | Transforma uma correção sua em padrão, salvo em `memoria/padroes.md` |
| `/reproduzir` | Em bugs: escreve primeiro o teste que falha com o mesmo erro relatado e registra o "antes" na Evidência; termina com o roteiro de teste na UI, que vira os cenários do PR |
| `/revisao` | Revisa o bloco implementado (erros, contexto da task e testes), com um revisor independente em paralelo, e pede permissão para commitar |
| `/commit` | Commita o bloco com mensagem baseada no diff e no contexto da task, após confirmação |
| `/worktree-task 23700` | Abre a task num worktree (branch `fin-23700-<slug>`) pelos scripts da skill `worktree` do repo e mostra os comandos do VS Code e do Claude; também `nova`, `listar` e `remover`. O documento da task continua no checkout principal |

> [!TIP]
> Dentro do plugin, o Claude Code pode exibir as skills com prefixo, como `/perro:task`. Mencionar o número ou ID da issue na conversa também aciona a skill.

<details>
<summary><strong>📄 Exemplo: documento gerado pelo <code>/task</code></strong></summary>

```markdown
# fin-0000 — Ajustar cálculo de taxa

- **Link:** https://github.com/olist/erp/issues/0000
- **Status:** To do
- **Branch:** fin-0000/ajusta-calculo-taxa
- **Fase atual:** implementacao
- **PR:** —

## Problema
- **Situação atual:** a taxa é calculada sobre o valor bruto
- **Comportamento esperado:** calcular sobre o valor líquido
- **Impacto:** vendedores veem valor incorreto no extrato
- ...

## Lacunas
- Não está claro se a regra vale para pedidos já faturados

## Confiança no entendimento
- Média — critérios de aceite não definidos na task

## Fatos observados
- A taxa usa `pedido.valorBruto` em `TaxaService.php:42`

## Decisões
- 2026-11-04: calcular sobre o valor líquido em `TaxaService::calcular`; teste que falha antes da correção

## Evidência
_Pendente: testes e checagens rodados, com resultado._

## Deixado de fora
- Pedidos já faturados: a issue não define a regra; perguntar ao PO
```

O documento é o **estado da task fora da conversa**: cada skill lê só as seções que usa e atualiza a sua parte (a tabela completa está na skill `task`). A **Fase atual** avança `entendimento → analise → implementacao → revisao → pr → concluida`, e as **Decisões** só são gravadas depois da sua aprovação. Assim dá para usar `/clear` a qualquer momento e retomar dias depois.

Quando a issue tem mais de uma mudança, a `analise` propõe dividi-la em **etapas** (uma mudança por PR). O documento da issue vira a task-mãe, com a seção `## Etapas` (`| Etapa | Issue | Branch | Fase | PR |`) e a Fase `etapas`; cada etapa tem sub-issue, branch `<ID-etapa>/<slug>` e documento próprio com o campo `Task-mãe`. `commit`, `pr` e `retro` mantêm a linha da etapa em dia, e a mãe fecha quando todas as etapas fecharem.

</details>

<details>
<summary><strong>💬 Exemplo: <code>/status</code> com troca de status</strong></summary>

```
/status realizei o estudo da issue e já possuo um plano de ação, move para in progress
```

Prévia exibida antes de publicar:

```
Issue: #0000
Comentário: dia 26/10 - realizei o estudo da task e já possuo um plano de ação
Status: To do → In progress
```

</details>

---

## 🛡️ Hooks

Regras mecânicas viram hook: rodam sempre, sem depender de o modelo lembrar. Julgamento continua nas skills.

| Hook | Quando | Nega | Pergunta |
|---|---|---|---|
| `proteger-git` | antes do Bash | commit em `main`/`master`, `--amend`, `--no-verify`, `commit -a`, `git add -A`/`.`/`-u`, mensagem fora de uma linha com 60–85 caracteres, `Co-Authored-By`, push forçado ou para `main`/`master` | todo commit e push válidos; push que apaga branch remota |
| `validar-pr` | antes do Bash | `gh pr create` sem `--title` ou com `--fill`, título sem `[Financeiro] `, com emoji ou tipo (`feat:`), sem a label `Financeiro` | todo `gh pr create`/`gh pr edit` válido |
| `proteger-secrets` | antes de Read, Edit, Write, Grep e Bash | ler, editar, imprimir ou versionar `.env*` (exceto `.example`/`.dist`…), chaves, `auth.json`, `.npmrc` etc.; `printenv` e `env` sozinho | — |
| `exigir-testes` | quando o Claude vai encerrar | encerrar com código editado e nenhum comando de teste rodado depois; o Claude volta para rodar os testes ou declarar que não rodou | libera na segunda tentativa, para não travar, e registra "liberado-sem-teste" |
| `contexto-task` | início da sessão (inclusive após `/clear`) | — | injeta título, fase atual, próximo passo, Objetivo, Decisões e Deixado de fora da task da branch; em etapa, a task-mãe e a fase das outras etapas |
| `editar-sem-decisao` | antes de Edit/Write | — | primeira edição de código da sessão quando a task ainda não tem Decisões aprovadas |
| `metricas` | fim da sessão | — | grava turnos, tokens, relido/gerado, ferramentas, testes e decisões dos hooks em `~/.claude/perro/sessoes.jsonl` |

Cada regra tem caso de teste em `hooks/testes/casos.json` (`make test`). Ao mudar um hook, adicione o caso que motivou a mudança.

Os dados locais ficam em `~/.claude/perro/` (ou em `PERRO_DADOS`), fora dos repositórios: `hooks.jsonl` (cada negação ou pergunta dos hooks) e `sessoes.jsonl` (uma linha por sessão, só números, nada do conteúdo da conversa). São a matéria-prima da futura `/retro`.

> [!TIP]
> Se o repositório usa um comando de teste que o `exigir-testes` não reconhece, defina `PERRO_TESTE_REGEX` (ex. `export PERRO_TESTE_REGEX='bin/testar'`).

---

## 🔄 Fluxo de trabalho

Cada task é linear (`entendimento → analise → implementacao → revisao → pr → concluida`), com loops locais e limitados; entre tasks, a `retro` e a `memorizar` fecham um ciclo de aprendizado que alimenta a próxima análise.

```mermaid
flowchart TD
    T["/task 23700<br/><i>entendimento</i>"] -- bug --> I["/investigar<br/>(investigador)"]
    T -- feature/refactor --> A
    I --> A["/analise<br/><i>analise</i>"]
    A --> P1{{"Pausa 1<br/>rodada de decisão"}}
    P1 -- não --> M["/memorizar"]
    M --> PD[(padroes.md)]
    PD -. lido por .-> A
    P1 -- refazer --> A
    P1 -- "sim, mais de uma mudança" --> ET["Etapas<br/>uma sub-issue, branch e PR por etapa"]
    ET -. cada etapa percorre o fluxo .-> CL1
    P1 -- sim --> CL1["/clear"]

    CL1 -- bug --> RP["/reproduzir<br/>teste deve falhar"]
    CL1 -- feature/refactor --> IM
    RP -- passou --> EX{{"Pausa de exceção"}}
    RP -- falhou --> IM["Implementação<br/><i>implementacao</i><br/>só o que está em Decisões"]
    IM --> VA["verificador amplo"]
    VA -- vermelho --> VF["corrige + verificador focado<br/>máx. 3 rodadas"]
    VF -- vermelho --> VF
    VF -- 4ª rodada --> EX
    VF -- verde --> VA
    VA -- verde --> RV["/revisao<br/><i>revisao</i><br/>revisor + verificador"]
    RV --> P2{{"Pausa 2<br/>achados"}}
    P2 -- corrigir --> VF
    P2 -- aprovado --> CM["/commit"]
    CM --> P3{{"Pausa 3<br/>commit e PR"}}
    P3 --> PR["/pr<br/><i>pr</i>"]
    PR --> FE["Fechamento<br/>relatório final, armadilhas (Pausa 4), /status"]
    FE --> CL2["/clear"]
    CL2 --> RT["/retro<br/><i>concluida</i><br/>(retrospectivo)"]
    RT -- padrão --> PD
    RT -- "skill ou hook" --> HS["skills/ e hooks/<br/>make release"]
    HS -. próxima task .-> T
```

Em qualquer fase, quando o contexto passa do limite (`medir-contexto`), o orquestrador salva um checkpoint no documento, você digita `/clear` e `segue`, e o hook `contexto-task` retoma pelo **Próximo passo**.

### 🤖 Agentes

| Agente | Modelo | Usado por | O que faz |
|---|---|---|---|
| `investigador` | Sonnet | `/investigar` (modo bug), `/analise` (modo mapa) | Explora código e git em background, sem alterar nada, e devolve só o relatório |
| `revisor` | o da sessão | `/revisao` | Revisa o diff contra o contrato da task sem ver a conversa, sem o viés de quem implementou |
| `verificador` | Haiku (esforço baixo) | `/reproduzir`, `/revisao`, `/fluxo` | Roda testes, lint e tipos e devolve só o resultado compacto. Modo `amplo` (escopo do bloco) ou `focado` (só as falhas); a verificação é ampla → focada → ampla. Conta como teste para o hook `exigir-testes` |
| `retrospectivo` | Sonnet | `/retro` | Lê os transcripts da task pela linha do tempo compacta (`scripts/linha_do_tempo.py`) e devolve os achados e o custo por sessão |
| `orquestrador` | o da sessão | Sessão principal (`claude --agent perro:orquestrador`, no repositório da task; sugestão de função no shell: `perro 23700` abre o orquestrador já rodando `/fluxo 23700`) | Mantém o prompt padrão do Claude Code; o hook `contexto-task` injeta a skill `fluxo` ao abrir a sessão |

O modelo de cada agente fica no frontmatter (`model`, `effort`) em `agents/`. A conversa principal usa o modelo escolhido em `/model`. Trabalho mecânico (rodar testes) vai para o Haiku; busca ampla, cuja conclusão a conversa principal confere, vai para o Sonnet; julgamento independente (revisão) fica com o modelo da sessão.

Na sessão do orquestrador, o hook `medir-contexto` avisa quando o contexto passa de `PERRO_LIMITE_CONTEXTO` (padrão 120 mil tokens). O orquestrador então salva um checkpoint no documento da task e pede `/clear` seguido de `segue`.

---

## 🚀 Instalação

### Pré-requisitos

| Ferramenta | Uso |
|---|---|
| [Claude Code](https://docs.claude.com/en/docs/claude-code) | Executa o plugin |
| [`gh`](https://cli.github.com) autenticado (`gh auth login`; para trocar Status no Project, `gh auth refresh -s project`) | Skills `task`, `status` e `pr` |
| `git`, `make` e `python3` | Automação do repositório |

### 1. Clone o repositório

```bash
git clone <url-do-repositorio> ~/Documents/projects/perro
```

> [!NOTE]
> As skills leem os padrões em `~/Documents/projects/perro/memoria/padroes.md`. Se clonar em outro caminho, ajuste esse caminho nas skills `analise` e `memorizar`.

### 2. Instale no Claude Code

```
/plugin marketplace add ~/Documents/projects/perro
/plugin install perro@perro
```

Abra uma nova sessão e rode `/task` com o número de uma issue para validar.

<details>
<summary><strong>Prefere testar sem instalar?</strong></summary>

```bash
cd ~/Documents/projects/perro
make dev
```

Abre o Claude Code com a versão local do plugin, só para aquela sessão.

</details>

---

## 🛠 Desenvolvimento

```bash
make help
```

| Comando | O que faz |
|---|---|
| `make check` | Valida os JSONs e o frontmatter das skills |
| `make test` | Roda os casos de teste dos hooks |
| `make dev` | Abre o Claude Code com a versão local, sem instalar |
| `make bump BUMP=minor` | Incrementa a versão (`patch`, `minor` ou `major`) |
| `make commit MSG="..."` | Commita com a versão na mensagem |
| `make update` | Atualiza o plugin instalado |
| `make release MSG="..."` | `check` → `test` → `bump` → `commit` → `update` |

### Estrutura

```
~/Documents/projects/perro/
├── .claude-plugin/
│   ├── plugin.json          # metadados e versão
│   └── marketplace.json     # marketplace local
├── skills/
│   ├── task/SKILL.md
│   ├── analise/SKILL.md
│   ├── status/SKILL.md
│   ├── memorizar/SKILL.md
│   ├── revisao/SKILL.md
│   └── commit/SKILL.md
├── hooks/
│   ├── hooks.json           # registro dos hooks no plugin
│   ├── proteger_git.py
│   ├── validar_pr.py
│   ├── proteger_secrets.py
│   ├── exigir_testes.py
│   ├── metricas.py
│   ├── contexto_task.py
│   ├── editar_sem_decisao.py
│   ├── perro_shell.py       # parser de comando e leitura do histórico
│   └── testes/              # casos.json + rodar.py
├── memoria/
│   └── padroes.md           # padrões aprendidos
├── Makefile
└── README.md
```

<details>
<summary><strong>⚠️ Plugin não atualizou?</strong></summary>

1. Confirme que a versão subiu: `make version`
2. Rode `/plugin marketplace update perro` dentro do Claude Code
3. Se ainda não atualizou, reinstale:
   ```
   /plugin uninstall perro@perro
   /plugin install perro@perro
   ```
4. Abra uma nova sessão

</details>

---

## 🤝 Como contribuir

### Fluxo

1. Crie uma branch: `git checkout -b <ID-da-task>/<descricao-curta>`
2. Faça a mudança e teste com `make dev`
3. Valide com `make check`
4. Abra um Pull Request explicando **o que mudou** e **por quê**

### Criando uma nova skill

```bash
mkdir -p skills/minha-skill
```

Crie `skills/minha-skill/SKILL.md`:

```markdown
---
name: minha-skill
description: O que a skill faz e quando deve ser usada. Seja específico sobre os gatilhos.
---

# Minha skill

Instruções para o agente.
```

<details>
<summary><strong>📐 Boas práticas para skills</strong></summary>

- **Uma skill, uma ação.** Se o comportamento depende do estado, provavelmente são duas skills.
- **Explique o porquê**, não só a regra. O agente lida melhor com casos de borda quando entende o motivo.
- **Confirme antes de ações visíveis ao time**, como comentários, troca de status e push.
- **Formato de saída fixo**, para comparar resultados entre versões.
- **Mantenha o `SKILL.md` enxuto.** Se passar de ~300 linhas, separe em arquivos de referência.

</details>

### Regras

> [!CAUTION]
> - Nunca inclua secrets, tokens ou credenciais. Referencie apenas o nome da variável de ambiente.
> - Exemplos, testes e documentação usam **somente dados fictícios**.
> - Não versione documentos de `.harness/tasks/`: eles contêm contexto de tarefas reais.

### Commits

Prefira mensagens curtas, com o escopo na frente:

```
analise: adiciona plano de validação
status: permite trocar status da task
```

---

<p align="center">
  Feito com ☕ por André Santos
</p>



### Skills pendentes
- adicionar skill para escrever o texto do PR com o contexto da task (`.harness/tasks/<ID>.md`), seguindo o template que eu selecionar