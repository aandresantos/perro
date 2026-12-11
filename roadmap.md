# Roadmap do perro

Mapa de onde o harness está e aonde queremos chegar. Ele está organizado em três níveis:

- **Degrau:** etapa de maturidade do harness como um todo.
- **Atividade:** uma frente de trabalho dentro do degrau.
- **Nível:** etapa de maturidade de cada atividade.

Inspirado na apresentação "Como montar o seu harness no Claude Code" (conceitos de harness, princípios e evolução em degraus).

## Como usar este arquivo

- **Só subimos de degrau quando o anterior funcionou em tasks reais.** O critério está em "Pronto quando".
- **O harness só muda por falha observada.** Todo nível novo cita a falha que o motivou. Nível sem falha observada fica como 💡 até a falha aparecer.
- **Regra mecânica vira hook; julgamento vira instrução de skill; preferência pontual vira memória.**
- Ao concluir um nível, marque ✅ com a versão do plugin. Se um nível for descartado, mova para "Recusados" com o motivo.

| Marca | Significado |
|---|---|
| ✅ | Feito (versão) |
| 🔜 | Próximo, já decidido |
| ⬜ | Planejado, com falha observada ou dependência clara |
| 💡 | Ideia sem falha observada ainda; só entra quando a falha aparecer |

## Princípios

1. **Julgar antes de executar:** o Claude propõe, eu aprovo, só o aprovado é feito.
2. **A task é hipótese:** código, logs e dados são a prova.
3. **Corrigir o tipo de erro, não só a ocorrência:** procurar casos irmãos.
4. **Código que ninguém pediu é defeito:** o que fica de fora é listado com motivo; nada some em silêncio.
5. **Regra mecânica vira hook; julgamento vira instrução.**
6. **O harness só muda por falha observada**, nunca "porque pode ser útil".

## Visão geral

| Degrau | Problema | Atividades | Situação |
|---|---|---|---|
| 1. Fundação | Reexplicar o jeito de trabalhar a cada sessão e corrigir sempre os mesmos deslizes | 1.1 Hooks · 1.2 Estado da task · 1.3 Rodada de decisão · 1.4 Retro · 1.5 Custo | Em andamento |
| 2. Peças separadas | Skills longas que fazem tudo: mais fácil pular passo, mais contexto ocupado | 2.1 Casos irmãos · 2.2 Teste primeiro em bug · 2.3 Subagentes · 2.4 Relatório final · 2.5 Origens de task · 2.6 Testes de integração e funcionais | Em andamento |
| 3. Conhecimento fora da sessão | O que se aprende de um módulo morre com a task | 3.1 Notas por módulo · 3.2 Estudos de módulo · 3.3 PRs de referência · 3.4 Padrões filtrados | Não iniciado |
| Transversal | Distribuição, configuração e interface | T.1 Configuração e portabilidade · T.2 Interface | Não iniciado |

---

## Degrau 1: Fundação

**Pronto quando:** algumas tasks reais passaram pelo fluxo `/task → /analise → implementação → /revisao → /commit → /pr`, todas com retro, sem bloqueio indevido dos hooks.

### 1.1 Hooks de regras mecânicas

Regras que não dependem de o modelo lembrar. Cada hook tem casos de teste em `hooks/testes/casos.json`.

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | `proteger-git` e `validar-pr`: commit, push e PR no padrão; confirmação antes de commit, push e PR | Regras da skill `commit` e `pr` dependiam de o modelo lembrar | ✅ v1.4.0 |
| 2 | `proteger-secrets`: nada de ler, imprimir ou versionar `.env`, chaves, `auth.json` | Regra corporativa (secrets só pelo nome) | ✅ v1.4.0 |
| 3 | `exigir-testes`: não encerrar com código editado sem rodar teste | Padrões de 29/10 ("por que isso não foi testado?") | ✅ v1.4.0 |
| 4 | Registro de cada decisão dos hooks em `hooks.jsonl` | Dar dados para a retro | ✅ v1.4.0 |
| 5 | Verificação depois de editar: lint, `php -l` e checagem de tipos só no arquivo alterado | Erros achados tarde, na revisão ou na suíte | ⬜ Depende de saber como o ERP roda lint (container?) |
| 6 | Hook ligado ao estado: `proteger-git` pede confirmação no commit quando a Evidência da task não tem a linha `— revisão:` da `/revisao` (sem script de estado; busca textual) | Retros fin-25050 e fin-23957 (2ª ocorrência): commit antes da revisão nas duas tasks | ✅ (próximo release) |
| 7 | Camadas: regra do time no Husky/commitlint do repositório e proteção de `main` no GitHub; o perro fica só com as regras do agente | Evitar duas fontes para a mesma regra | ⬜ Depende de saber o que o repositório do ERP já valida |
| 8 | `editar-via-bash`: nega edição de código pelo shell (`sed -i`, redirecionamento, `tee`, script gravando arquivo); `proteger-git` deixa de pausar em commit válido (fica no push) | Retro fin-23700: edições via `python3`/heredoc escaparam do `exigir-testes` e o commit saiu sem testes; 5 de 7 pausas de hook foram só "sim" | ✅ (próximo release) |
| 9 | `exigir-testes` e `editar-via-bash` ignoram arquivos em `/tmp`; `proteger-secrets` nega senha de banco na linha de comando (`mysql`/`mariadb -p<valor>`, `--password=`) | Retro fin-23952: 3 bloqueios indevidos por scripts de diagnóstico em `/tmp`; senha do MariaDB local gravada no transcript | ✅ (próximo release) |
| 10 | `editar-via-bash`: em script, conta como alvo só literal que é caminho (inclusive f-string/template e argumento do interpretador), ignorando leituras e `.replace` de texto; `proteger-secrets` nega `MYSQL_PWD=<valor>` literal (prefixo, `export`, `-e`/`--env=`), olhando também `sh -c`/`bash -c` e corpo de heredoc, e permite `MYSQL_PWD="$VAR"` | Retro fin-23575: 4 de 5 negações do `editar-via-bash` foram indevidas (doc da task e SQL em `/tmp` citando arquivos de código); `MYSQL_PWD=<literal>` em `docker exec -e` passou e gravou a senha no transcript | ✅ (próximo release) |

### 1.2 Estado da task (`.harness/tasks/<ID>.md`)

Memória de cada task fora da conversa, para dar `/clear` e retomar.

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Contrato do estado: Fase atual, Fatos, Causa raiz, Casos irmãos, Decisões, Evidência, Deixado de fora; cada skill lê e escreve só a sua parte | `revisao` e `commit` liam seções que ninguém criava; o que era decidido se perdia no `/clear` | ✅ v1.5.0 |
| 2 | Hooks `contexto-task` (injeta fase e decisões ao abrir ou limpar a sessão) e `editar-sem-decisao` (confirmação ao editar sem decisão) | Reexplicar a task depois de `/clear`; código antes da decisão | ✅ v1.5.0 |
| 3 | Estado verificado: script que edita as seções de forma determinística e hook que valida as transições de fase | Só se as retros mostrarem fase pulada ou documento desatualizado | 💡 |
| 4 | Leitura enxuta: cada fase lê só as seções que usa; contexto injetado mais curto | Medir antes em `sessoes.jsonl` (1.5) | 💡 |
| 5 | Ao fechar a task, extrair armadilhas do módulo para notas (liga com 3.1) | O aprendizado do módulo morre com a task | ✅ (próximo release): passo "Armadilhas do módulo" no Fechamento da `fluxo`, ver 3.1 nível 1 |
| 6 | Task com etapas: seção **Etapas** no documento, cada uma com branch, fase, commits e PR próprios; a Fase atual e o fechamento passam a valer por etapa | fin-23952 (2 ocorrências): etapa tratada como task separada, fase editada à mão, dois documentos de PR e commits de 3 branches misturados. Retro fin-25050 (3ª): a etapa ficou com duas chaves (`fin-25050` nas métricas, `fin-23952.md` no documento) | ✅ (próximo release): task-mãe com `## Etapas` e Fase `etapas`, cada etapa com documento (campo `Task-mãe`), sub-issue e branch próprios; `analise`, `task`, `commit`, `pr`, `fluxo`, `retro` e `contexto-task`. Plano: `memoria/planos/2026-11-17-etapas-e-notas.md` |

### 1.3 Rodada de decisão na análise

Uma pausa de decisão com perguntas fechadas, cada uma com recomendação; um "sim" aceita tudo.

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Fim da `analise` vira uma rodada de perguntas fechadas com recomendação: solução, casos irmãos, testes, logs e métricas; as respostas alimentam **Decisões** | Hoje a análise termina em "pare e aguarde", sem decisões explícitas | ✅ v1.8.0 |
| 2 | Pergunta obrigatória de logs e métricas, mesmo quando a recomendação é "não": qual log, qual métrica e onde, seguindo o padrão do módulo | Logs e métricas decididos depois do incidente, e não junto com a correção | ✅ v1.8.0 (o `investigador` informa o que o fluxo já loga e mede) |
| 3 | Uma única pausa de decisão por task; o que surgir depois entra como ajuste registrado | Critério de pronto do degrau 2 | ⬜ |

### 1.4 Retro

O harness aprende com cada task. Hoje o `/memorizar` só age quando eu percebo a correção.

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | `/retro` ao fim da task, em sessão limpa: o agente `retrospectivo` lê os transcripts (pela linha do tempo compacta), `hooks.jsonl` e `sessoes.jsonl` (que agora guarda o caminho do transcript); aponta correções de rumo, pausas só "sim", fase pulada, o que a revisão achou e o custo | O `memorizar` é reativo e depende de eu notar; a retro na mesma conversa justifica o que fez | ✅ v1.10.0 |
| 2 | Classificar cada falha e propor o ajuste: mecânica → hook com teste; passo esquecido → skill; preferência → `padroes.md`; pausa só "sim" → corte; não compensa → recusada | Escolher a ferramenta certa para cada falha | ✅ v1.10.0 |
| 3 | Registro de recusados na seção **Recusados** deste roadmap (uma fonte só), conferido pela retro antes de propor | Evitar rediscutir o que já foi descartado | ✅ v1.10.0 |
| 4 | Retro revisa as anteriores: desfaz correções exageradas e padrões que não se pagaram | "A retro também erra" | ⬜ |
| 6 | Revisão do entregue: antes do registro, a `retro` chama o `revisor` com o diff do perro e as propostas aprovadas como contrato (contradição ou repetição entre skills, cobertura do achado, tamanho da skill, casos de teste do hook) | 2026-11-17: uma retro da retro anterior, na mesma sessão, encontrou mudanças que a primeira deixou passar | ✅ (próximo release) |
| 5 | Migrar padrões mecânicos de `padroes.md` para hook ou skill (ex.: "rodar testes" já virou `exigir-testes`) | Padrão em memória depende de o modelo ler e lembrar | ⬜ |

### 1.5 Custo

Medir antes de prometer: custo ≈ turnos × contexto.

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | `metricas`: uma linha por sessão em `sessoes.jsonl` (turnos, tokens, relido/gerado, ferramentas, testes, hooks) | Custo sem saber de onde vem | ✅ v1.4.0 |
| 2 | Relatório por task: somar as sessões da mesma task (`make custo` ou dentro da `/retro`) | Uma task tem várias sessões | ⬜ |
| 3 | Comparar antes e depois de cada mudança no harness (ex.: `/clear` depois da decisão, subagentes) | Saber se a mudança reduziu custo de verdade | ⬜ |
| 4 | Limpeza de contexto no orquestrador: hook `medir-contexto` (UserPromptSubmit, só no orquestrador) avisa acima de `PERRO_LIMITE_CONTEXTO`; a `fluxo` define pontos de limpeza, salva checkpoint com **Próximo passo** e pede `/clear` + `segue`. O modelo não executa `/clear` | Conversa longa relida a cada turno | ✅ v1.9.0 |
| 6 | `medir-contexto` também em sessões fora do orquestrador quando a branch tem documento de task | Retro fin-23952: sessão sem o orquestrador ficou 4 dias sem `/clear`, chegou a 370 mil tokens de contexto e releu 67 mi de tokens do cache (78% da task) | ✅ (próximo release) |
| 7 | `medir-contexto` escalonado: a partir de 1,25x o limite pede checkpoint e `/clear` ao fim da resposta, mesmo no meio da etapa (exceto rodada de verificação); cada aviso grava em `hooks.jsonl` | Retro fin-23957 (2ª ocorrência, adiado em fin-23952): 3 sessões chegaram a 150 mil tokens sem checkpoint; o aviso não deixava rastro para a retro | ✅ (próximo release) |
| 8 | `metricas` atribui a sessão ao repo do primeiro cwd do transcript (não ao `cd` final do shell) e grava `task: null` quando todas as edições caem fora desse repo | Retro do plano etapas-e-notas: sessões que editaram o perro a partir do tinyerp foram gravadas como fin-23963 (6 mi de cache somados à task errada) e uma como repo "estudar-modulo" | ✅ (próximo release) |
| 9 | Investigar sessões com a mesma linha do tempo em dois transcripts (resume ou fork) e hooks atribuídos à sessão anterior; evitar somar o custo duas vezes | Retro fin-25420: 8a90ac30 e 4ed77a13 repetem a conversa a partir de 14:23 e os hooks dela ficaram na 8a90ac30 (~0,8 mi possivelmente em dobro); causa não confirmada | ⬜ |
| 5 | Modelo por camada: `verificador` no Haiku (esforço baixo), `investigador` no Sonnet, `revisor` e orquestrador no modelo da sessão | Nem toda etapa precisa do modelo mais caro | ✅ v1.9.0 (medir com o nível 3) |

---

## Degrau 2: Peças separadas

**Pronto quando:** cada task tem uma única pausa de decisão e a revisão não acha regressão.

### 2.1 Casos irmãos

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Em bug, a skill `investigar` (peça separada da `analise`) levanta fatos, histórico e hipóteses e procura o mesmo defeito em outros lugares (busca no código, `git log -S`); a `analise` leva "entra na correção?" para as Perguntas | Corrigir o caso relatado e esquecer os irmãos | ✅ v1.6.0 |
| 2 | A `revisao` procura no repositório o mesmo padrão que o diff corrigiu (feito pelo agente `revisor`, 2.3 nível 3) | Irmão achado só no code review | ✅ v1.7.0 |
| 3 | Subagente dedicado à busca de casos irmãos (liga com 2.3) | Busca ampla ocupa contexto da conversa principal | 💡 |

### 2.2 Teste primeiro em bug

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Na implementação de bug, o teste vem primeiro e precisa falhar com o mesmo erro relatado (skill `reproduzir`, primeiro passo das Decisões) | Correção sem prova de que atacou a causa | ✅ v1.7.0 |
| 2 | Evidência registra o teste falhando antes (`reproduzir`) e passando depois (`revisao`, que bloqueia sem o "antes") | Prova no PR | ✅ v1.7.0 |
| 3 | A `reproduzir` termina com o roteiro de teste na UI (pré-condições, cenários, hoje × esperado), registrado na Evidência e usado nos cenários e vídeos do PR | Pedido em uso real: testar na UI depois de reproduzir | ✅ v1.8.0 |
| 4 | Hook confere no histórico que o teste falhou antes da edição da correção | Só se a instrução for ignorada nas retros | 💡 |

### 2.3 Subagentes no trabalho pesado

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Agente `investigador` em background: modo bug na `investigar`, modo mapa na `analise`; a conversa principal recebe só o relatório e confere os pontos-chave | Contexto longo encarece a task inteira; trabalhar em paralelo enquanto a busca roda | ✅ v1.7.0 (medir com 1.5 antes e depois) |
| 2 | Consulta de logs e métricas (Datadog, Sentry) em subagente durante a auditoria | A task é hipótese; logs são prova | 💡 |
| 3 | Agente `revisor` em paralelo na `revisao`: recebe só o diff e o contrato da task, nunca a conversa; também busca casos irmãos não corrigidos (cobre 2.1 nível 2) | Revisão ancorada na própria implementação. Entrou sem falha observada, a pedido, para o trabalho em background | ✅ v1.7.0 |
| 4 | Agente `verificador`: roda testes, lint e tipos e devolve só o resultado; usado na reprodução, no loop de verificação e na revisão; o hook `exigir-testes` conta a chamada como teste | Saída de teste é o que mais enche o contexto | ✅ v1.9.0 |
| 5 | Orquestrador único: agente da sessão `perro:orquestrador` (corpo vazio, para manter o prompt padrão) + skill `fluxo` injetada pelo `contexto-task` via `agent_type`; encadeia skills e agentes, loop de verificação com até 3 rodadas, pausas só na decisão, nos achados da revisão e no commit/PR | Usuário no meio de etapas que não decidem nada. Obs.: `skills:` no frontmatter não pré-carrega no agente da sessão com corpo vazio (testado) | ✅ v1.9.0 |
| 6 | Verificação ampla → focada → ampla: com falha, as rodadas seguintes rodam só os testes que falharam (o `verificador` devolve identificadores e comando); com as falhas verdes, uma rodada ampla final por garantia | Rodar o escopo inteiro a cada tentativa de correção | ✅ v1.10.0 |
| 7 | Pontos de limpeza por fronteira de etapa (sempre após a decisão e antes da retro; nunca entre reprodução e correção nem no meio da verificação); achado do revisor só é descartado com prova no código e aparece para o usuário | Revisão e retro herdando o viés da conversa | ✅ v1.10.0 |

### 2.4 Relatório final

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Fechamento na `fluxo`: seção **Relatório final** no documento (feito com evidência, deixado de fora com motivo e o que destrava, link do PR); a fase vira `concluida` na retro | "Nada some em silêncio" | ✅ v1.10.0 |
| 2 | Deixado de fora aparece no PR | Revisor sem saber o que ficou de fora | ⬜ |
| 3 | Entrega antecipada: Roteiro de teste na UI por tela (com como obter os dados) ao fim da verificação; **Casos alterados** (antes → depois) no Relatório final e ao fim da validação manual | fin-23952: o usuário pediu o roteiro ("como posso começar a testar isso?") e o resumo para a daily (2ª ocorrência do "Deixado de fora na entrega") | ✅ v1.11.1 |

### 2.5 Origens de task

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Issue do GitHub (`/task`) | Origem atual | ✅ v1.3.2 |
| 2 | Outras origens (alerta, pedido direto sem issue), cada uma com o seu arquivo de entrada | Só quando uma task real chegar por outra origem | 💡 |

### 2.6 Testes de integração e funcionais

A reprodução (2.2) e a verificação (2.3) já funcionam no unitário. O custo agora está em preparar ambiente, dados e simulação para os testes de integração e para a validação na UI. Cada nível depende do anterior. Leituras de apoio: Khorikov (*Unit Testing Principles, Practices, and Patterns*) para as fronteiras de mock e *Software Engineering at Google*, caps. 11–14.

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Ambiente de teste conhecido: os comandos de integração e funcional de cada repo e os pré-requisitos deles (ex.: `testes/integracao/dev.env`) ficam registrados na skill de testes do repo ou no estudo do módulo; a `reproduzir` e o `verificador` conferem os pré-requisitos antes de rodar e dizem o que falta | Retro fin-23952: o teste de integração do DDA não rodou por falta do `dev.env`, e preparar o ambiente levou ~70 min (contexto de 143 mil para 260 mil). Decisão em aberto "Comandos do ERP" | ⬜ Depende de mapear os comandos do ERP (liga com 1.1 nível 5) |
| 2 | Dados de teste por módulo: seed fictício e reaproveitável (criar → usar → limpar), guardado junto das armadilhas do módulo (3.1), em vez de um script novo em `/tmp` a cada task. A massa de dados (volume, latência) entra nas Decisões | Retro fin-25420: ~8 perguntas sobre o teste local, seed apagado e recriado. Retro fin-23575: massa de 215 mil lançamentos fora das Decisões, 1ª rodada sem latência. Retro fin-23952: "como eu consigo o id..." | ⬜ |
| 3 | Acesso ao banco local pelo caminho aprovado: wrapper ou comando documentado que lê a credencial de variável de ambiente, para seed e diagnóstico. O `proteger-secrets` continua negando, mas o agente já sabe o caminho certo | 3 ocorrências de senha inline: fin-23952 (gravada no transcript), fin-25613 (2 negações) e fin-23575 (`MYSQL_PWD` gravado) | ⬜ |
| 4 | Infra de UI reaproveitável: um runner Playwright por repo (um cenário por vez, no Chrome do host, avanço passo a passo, como em `padroes.md`), usado pelos cenários do roteiro, em vez de montar a simulação a cada task | Retro fin-25613: ~4 h e 49% do cache lido em simulação antes do teste de reprodução; runner refeito 3 vezes e 5 correções do usuário | ⬜ Medir na próxima task com UI se o padrão e o ajuste da `fluxo` bastaram |
| 5 | Medir a preparação: tempo e cache gastos com ambiente, dados e simulação por task, separados da implementação (liga com 1.5 nível 2) | fin-23952 e fin-25613 só foram quantificadas lendo à mão na retro | ⬜ |
| 6 | Dublês fiéis: o mock de dependência externa reproduz os ramos reais (timeout, erro HTTP, payload inválido), e não só o caminho feliz; só se mocka o que é externo | Retro fin-25613: o `code` 500 do RestClient escondia o ramo de timeout (o revisor pegou; ficou como armadilha do módulo) | 💡 Ocorrência única |
| 7 | Critério de nível na `reproduzir`: quando a causa está em SQL, ACL ou na combinação de telas, ir direto para integração em vez de forçar o unitário | Sem falha observada: a reprodução unitária funcionou em fin-23952 e fin-25613 | 💡 |
| 8 | Roteiro de UI vira teste funcional versionado, quando o repo tiver suíte E2E | Sem falha observada; o roteiro hoje serve à validação manual e aos vídeos | 💡 |
| 9 | Testes instáveis: o `verificador` marca flaky em Observações e a retro conta as ocorrências | Sem falha observada | 💡 |

---

## Degrau 3: Conhecimento fora da sessão

**Pronto quando:** pego outra task do mesmo módulo sem reexplicar.

### 3.1 Notas por módulo (armadilhas)

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Notas por módulo, alimentadas ao fechar a task (1.2 nível 5): seção `## Armadilhas` no `estudo.md` da skill `estudar-modulo` do repositório (local, fora do git), sem armazenamento paralelo no perro | A próxima task investiga tudo de novo. Retro fin-23952: preparar o ambiente local para validar a conciliação DDA (mocks, CNPJ, vínculo, ACL) levou cerca de 70 min e fez o contexto ir de 143 mil para 260 mil tokens | ✅ (próximo release): passo no Fechamento da `fluxo`, com aprovação. Plano: `memoria/planos/2026-11-17-etapas-e-notas.md` |
| 2 | `contexto-task` ou `analise` carregam as notas dos módulos que a task toca | Notas que ninguém lê não ajudam | ⬜ |
| 3 | A retro mantém as notas: remove o que ficou desatualizado | Nota errada é pior que nenhuma | ⬜ |

### 3.2 Estudos de módulo

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Mapa de um módulo (fluxo, consumidores, testes, armadilhas) gerado uma vez e reaproveitado na análise | Exploração repetida do mesmo módulo | 💡 |

### 3.3 PRs de referência

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Lista de PRs exemplares por tipo de mudança, usada pela análise para propor estrutura | Ex.: padrão de 27/10 (estrutura de arquivos desproporcional) | 💡 |

### 3.4 Padrões filtrados

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Skills leem só os padrões cujo "Aplicar em" casa com a etapa | `padroes.md` inteiro lido em toda análise e revisão | ⬜ Quando o arquivo crescer |
| 2 | Hook injeta só os padrões relevantes para a fase atual | Depender de o modelo ler o arquivo | 💡 |

---

## Transversal

### T.1 Configuração e portabilidade

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Caminho de `padroes.md` relativo ao plugin, em vez de fixo em `~/Documents/projects/perro` | Quebra se o repositório for clonado em outro lugar | ⬜ |
| 2 | Configuração por repositório: prefixo do PR, faixa da mensagem de commit, branches protegidas, comandos de teste | Valores fixos nos hooks valem para todo repositório | 💡 |
| 3 | Pronto para outras pessoas instalarem (readme, valores padrão, nada pessoal fixo) | Compartilhar com o time | 💡 |

### T.2 Interface

| Nível | O que entra | Falha / motivo | Situação |
|---|---|---|---|
| 1 | Mod visual com checklist do plano e da fase atual acima do prompt (como o "Clean View" da apresentação) | Acompanhar uma task longa | 💡 |

---

## Decisões em aberto

| Tema | Pergunta | Onde impacta |
|---|---|---|
| Confirmação em dobro | A skill `commit` mostra prévia e o hook pede confirmação de novo. Manter ou liberar commit válido? | 1.1 |
| Comandos do ERP | Quais comandos de teste e lint o ERP usa (PHPUnit no container?) | 1.1 nível 5, `exigir-testes` |
| Husky/commitlint | O repositório do ERP já valida mensagem de commit? A faixa de 60–85 caracteres é do time ou pessoal? | 1.1 nível 7 |
| `cp .env.example .env` | Hoje negado. Mudar para pedir confirmação se atrapalhar o setup? | 1.1 nível 2 |
| Prefixo `[Financeiro]` | Fixo no hook; vira configuração quando outro time ou repositório usar | T.1 nível 2 |

## Recusados

| Ideia | Motivo | Data |
|---|---|---|
| Hook que detecta correção nas mensagens do usuário e sugere `/memorizar` | Identificar correção é julgamento, não regra mecânica; erraria muito. Papel da `/retro` (1.4) | 2026-11-04 |
| Barrar PR em draft | A skill `pr` cria em draft de propósito, para adicionar os vídeos antes da revisão | 2026-11-04 |
| Ajuste nos skills por o agente não saber que o menu legado está fora de uso e que o rollback está ativo | Conhecimento de domínio do ERP, não falha do harness (retro fin-23700) | 2026-11-09 |
| Tratar o crescimento de escopo durante a task (só correntistas → todos; menu → todos os links) | Foram decisões do usuário, registradas em Decisões; o fluxo absorveu (retro fin-23700) | 2026-11-09 |
| Tratar a tabela de UTMs para marketing como desvio | Pedido explícito do usuário fora do escopo, reaproveitado como inventário (retro fin-23700) | 2026-11-09 |
| Tirar a confirmação do `validar-pr` quando o PR é válido | Repetiu o "sim, pode criar" do usuário, mas na retro fin-23700 a pausa no push/PR foi a única útil; criar PR é ação externa (retro fin-23952) | 2026-11-10 |
| Excluir da conta da task a sessão aberta na branch só para uma pergunta fora da task | Custo baixo (3,9 min, 0,26 mi de cache); separar exigiria julgar o assunto da sessão (retro fin-23952) | 2026-11-12 |
| Padrão "perguntar antes de criar a branch se parte do master ou de release; PR aponta para o master" | Recusado pelo usuário na retro fin-23957 | 2026-11-17 |
| Tratar como falha a implementação exploratória sem testes ("caminho C para entender o código") | Foi decisão do usuário, registrada nas Decisões (retro fin-23957) | 2026-11-17 |
| Tratar sessões longas de retomada e perguntas fora da task (ex.: Claude in Chrome) como custo da task | Custo baixo (0,68 mi de cache) e assunto fora do fluxo (retro fin-25050) | 2026-11-17 |
| Exigir `/clear` entre retro, aplicação e planejamento do próximo nível na mesma sessão | O plano foi salvo em disco e implementado depois de `/clear`, sem correção do usuário (retro do plano etapas-e-notas) | 2026-11-17 |
| Cortar a pausa sobre onde guardar as notas por módulo | Ocorrência única; decisão de arquitetura legítima (retro do plano etapas-e-notas) | 2026-11-17 |
| Tratar como desperdício a chamada ao `retrospectivo` descartada | O usuário mudou o pedido logo depois (retro do plano etapas-e-notas) | 2026-11-17 |
| Reforçar na `fluxo` a proibição de editar pelo shell | O `editar-via-bash` barrou a única tentativa, sem custo (retro fin-25420) | 2026-11-18 |
| Cortar as confirmações seguidas do PR (pausa da `pr`, ask do push, ask do `validar-pr`) | Já recusado em fin-23952; sem fato novo (retro fin-25420) | 2026-11-18 |
| Reaproveitar o mesmo `verificador` (SendMessage) nas correções de achados do revisor | 4 subagentes em 15 min, ocorrência única e custo baixo; esperar a 2ª (retro fin-25613) | 2026-11-23 |
| Ajuste por `proteger-secrets` negar senha inline do banco | O hook barrou as 2 tentativas e o agente corrigiu com variável de ambiente (retro fin-25613) | 2026-11-23 |
| Ajuste no harness pelo `code` 500 do RestClient escondendo o ramo de timeout | Conhecimento do módulo (armadilha), e o revisor pegou (retro fin-25613) | 2026-11-23 |
| Cortar pausas que só geraram "sim" na fin-25613 | 3 pausas, sem repetição nas tasks recentes (retro fin-25613) | 2026-11-23 |
| Tratar as sessões quase vazias após `/clear` como desperdício | 2 sessões, 0,5 mi de cache (retro fin-25613) | 2026-11-23 |
| Ajuste por Decisão aprovada com a base da branch errada (master x release) | Já recusado na fin-23957; a lacuna existia e o usuário corrigiu, sem fato novo (retro fin-23575) | 2026-12-04 |
| Ajuste por XSS na concatenação nova do JS | O revisor pegou antes do commit; o harness funcionou (retro fin-23575) | 2026-12-04 |
| Ajuste pelos avisos do `medir-contexto` sem `/clear` na sessão pesada | 1ª ocorrência; esperar a 2ª (retro fin-23575) | 2026-12-04 |
| Tirar a confirmação do `validar-pr` e excluir a sessão fora da task | Já recusados (fin-23952), sem fato novo (retro fin-23575) | 2026-12-04 |


## Rascunhos do que quero adicionar
- ✅ v1.8.0 (2.2 nível 3) — toda vez que rodar o /perro:reproduzir, preciso que no final venha o passo a passo pra testar na UI