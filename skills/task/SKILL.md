---
name: task
description: Inicia o trabalho em uma issue do GitHub a partir do número (ex. 23700, #23700 ou fin-23700). Cria a branch no padrão do usuário e um documento temporário de contexto. Use quando o usuário informar o número de uma issue ou um ID no formato fin-NÚMERO, ou invocar /task.
---

# Task

Entrada: número da issue no GitHub (ex. `23700`, `#23700`, `fin-23700` ou a URL da issue). Se não vier no pedido, pergunte.

O **ID** usado em branch e documentos é `fin-<número>` (ex. `fin-23700`), sempre em minúsculas.

## 1. Buscar a issue

Use o `gh` no repositório atual:

```bash
gh issue view <número> --comments --json number,title,body,state,labels,assignees,url,comments,projectItems
```

Colete: título, descrição, estado, labels, responsáveis, critérios de aceite, sub-issues e issues/PRs vinculados (referências na descrição e nos comentários), nomes de anexos e comentários.
O **Status** é o campo `Status` do Project em `projectItems`; se a issue não estiver em nenhum Project, use o estado (`OPEN`/`CLOSED`).

Se o `gh` não estiver autenticado ou a issue não for encontrada, pare e avise. Não invente contexto.

## 2. Criar a branch

Padrão: `<ID>/<slug>` — ex. `fin-23700/ajusta-calculo-taxa-pix`

Regras do slug:

- derivado do título da issue, no mesmo idioma dele, sem tags como `[OCD]`
- minúsculas, kebab-case, sem acentos nem caracteres especiais
- 3 a 6 palavras, sem artigos e preposições
- o ID fica em minúsculas (`fin-23700`)

Antes de criar:

1. Se houver alterações não commitadas, pare e pergunte o que fazer.
2. Identifique a branch padrão do repositório, rode `git fetch` e crie a branch a partir dela atualizada.
3. Se já existir uma branch com o mesmo ID (ignorando a caixa) (local ou remota), não crie outra: mostre a existente e pergunte se deve fazer checkout.

Não faça push.

## 3. Criar o documento de contexto

Caminho: `.harness/tasks/<ID>.md` na raiz do repositório.

Garanta que `.harness/` esteja em `.git/info/exclude` (exclusão local, nada é commitado). Adicione a linha se não existir. Não altere o `.gitignore` do projeto.

Conteúdo:

```markdown
# <ID> — <título da issue>

- **Link:** <url da issue>
- **Status:** <status>
- **Branch:** <ID>/<slug>
- **Criado em:** <AAAA-MM-DD>
- **Fase atual:** entendimento
- **Próximo passo:** —
- **PR:** —

## Problema

- **Situação atual:** <o que acontece hoje>
- **Comportamento esperado:** <o que deveria acontecer>
- **Impacto:** <quem é afetado e como>
- **Onde ocorre:** <tela, fluxo, serviço ou pipeline envolvido>
- **Como reproduzir:** <passos, se for bug; senão "Não se aplica">

## Objetivo

<resumo em 2-3 frases do que precisa ser feito e por quê>

## Critérios de aceite

<lista extraída da issue; se não houver, escreva "Não definidos na issue">

## Contexto relevante

<pontos importantes da descrição e dos comentários; resuma, não copie>

## Dependências e issues vinculadas

<números e títulos de issues/PRs, ou "Nenhuma">

## Lacunas

<o que está ambíguo ou faltando na issue e precisa ser esclarecido>

## Confiança no entendimento

<resultado da revisão analítica do passo 4>

## Fatos observados

_Pendente: preenchido pela análise._

## Causa raiz

_Pendente: preenchido pela análise (só bugs)._

## Casos irmãos

_Pendente: preenchido pela análise._

## Decisões

_Pendente: aprovadas pelo usuário ao fim da análise._

## Evidência

_Pendente: testes e checagens rodados, com resultado._

## Deixado de fora

_Pendente: o que não será feito, com motivo._

## Commits

## Histórico de status
```

Ao escrever o documento:

- Não copie dados de clientes, e-mails, telefones, documentos ou tokens que apareçam na issue. Substitua por `[removido]`.
- A seção **Lacunas** é obrigatória e deve ser honesta; é ela que alimenta a análise seguinte.
- Da seção **Fatos observados** em diante, mantenha os marcadores `_Pendente: ..._`. Eles indicam o que ainda não foi feito, e os hooks do perro os usam para saber se já há decisão aprovada.
- No **Problema**, escreva só o que a issue sustenta. Se um campo não puder ser preenchido com base nela, escreva "Não informado na issue" e registre em Lacunas.

## 4. Revisar o documento

Releia o documento como um revisor cético, não como quem o escreveu. Verifique:

1. **Rastreabilidade:** cada afirmação vem da issue? Marque com `(inferido)` o que for dedução sua e não estiver explícito.
2. **Coerência:** o Objetivo resolve o Problema descrito? Os Critérios de aceite comprovam que o Objetivo foi atingido?
3. **Completude:** falta algo que impediria começar a implementar? Se sim, vai para Lacunas.
4. **Contradições:** descrição, comentários e critérios dizem coisas diferentes? Registre qual versão foi usada e por quê.
5. **Escopo:** o documento está maior que a issue? Remova o que não foi pedido.

Corrija o documento com base no que encontrar e preencha a seção **Confiança no entendimento** com:

- o que foi ajustado
- o nível de confiança no entendimento: Alto, Médio ou Baixo, com uma frase de justificativa

Se a confiança for Baixa, diga isso no fechamento e recomende esclarecer as lacunas antes do `/analise`.

## 5. Finalizar

Responda em poucas linhas: branch criada, caminho do documento, nível de confiança e as lacunas encontradas.
Sugira rodar `/investigar` em seguida se for bug, ou `/analise` nos demais casos.

## O documento como estado da task

O `.harness/tasks/<ID>.md` é a memória da task fora da conversa: permite `/clear` e retomar dias depois. Cada skill lê só o que usa e atualiza a sua parte:

| Skill | Lê | Escreve | Fase depois |
|---|---|---|---|
| `task` | — | topo, Problema → Confiança no entendimento | `entendimento` |
| `investigar` (bugs) | topo, Problema, Contexto relevante, Lacunas | Fatos observados, Causa raiz (só se confirmada), Casos irmãos (`a decidir`) | — |
| `analise` | topo, Problema, Objetivo, Critérios, Lacunas, Fatos observados, Causa raiz, Casos irmãos | Fatos observados, Causa raiz, Casos irmãos, Decisões, Deixado de fora (só após aprovação) | `analise` → `implementacao` |
| `reproduzir` (bugs) | Problema, Fatos observados, Causa raiz, Decisões | Evidência (reprodução antes) | — |
| `revisao` | Objetivo, Critérios, Decisões, Deixado de fora, Evidência | Evidência (em bug, reprodução depois), Deixado de fora | `revisao` |
| `commit` | Objetivo, Decisões | Commits | — |
| `pr` | Problema, Objetivo, Decisões, Evidência, Deixado de fora, Histórico de status | campo PR | `pr` |
| `status` | todo o documento (só para rascunho) | Histórico de status | — |
| `fluxo` (orquestrador) | topo e as seções da fase atual | Próximo passo, Evidência (rodadas de verificação), Relatório final | conforme a fase |
| `retro` | todo o documento | Fase atual, Próximo passo | `concluida` |

Fases válidas: `entendimento`, `analise`, `implementacao`, `revisao`, `pr`, `concluida`.
