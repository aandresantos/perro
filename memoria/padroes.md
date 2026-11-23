# Padrões

### Dimensionar a estrutura de arquivos ao tamanho da mudança; em features pequenas, agrupar em poucos arquivos

- **Por quê:** fragmentar uma feature pequena em muitos arquivos é over engineering; dificulta a leitura e a revisão sem trazer reuso.
- **Evidência:** "Preciso entender se há necessidade de termos alterações em 15 arquivos diferentes? Não estamos seguindo um caminho de over engineering? Me parece que poderiamos realizar essa implementação de forma muito mais enxuta"
- **Fiz:** separei um modal de ~540 linhas em 13 arquivos (Components/, Hooks/, Form/, api.ts, types.ts, stub em arquivo próprio), com wrappers de uma linha e testes de funções triviais → **Esperado:** poucos arquivos (componente + funções puras + teste), separando só quando um arquivo ficar grande ou a peça for reutilizada, e testes apenas para regras com valor.
- **Aplicar em:** análise (ao propor a estrutura) e implementação, principalmente de front.
- **Data:** 2026-10-27

### Ao mudar texto, constante ou contrato, buscar todos os usos no repo e rodar os testes da área antes de concluir

- **Por quê:** a mudança do texto do motivo quebrou um teste PHPUnit que eu não rodei; o usuário só descobriu ao executar a suíte.
- **Evidência:** "por que isso nao foi testado quando alterado? qual foi a brecha pros testes nao terem sido rodados?"
- **Fiz:** troquei a frase no controller, validei só com `tsc` e fui para o commit → **Esperado:** buscar o valor antigo em `src/`, `front/` e `testes/` (a pasta de testes é `testes/`, não `tests/`) e rodar os testes das pastas afetadas (`yarn run test:unit <pasta>` e/ou `test:unit:front`) antes de dizer que terminou.
- **Ampliação (2026-11-17, retro fin-23957):** em mudança de regra, buscar também as cópias da lógica (a mesma condição escrita em `templates/`, outras telas do fluxo, front e back), não só o texto ou a constante. Evidência: "to testando em contas a pagar, o botão some quando desabilito a exclusão no modulo de caixa"; a regra antiga continuava em `form.contas.pagar.php` e `form.borderos.php`.
- **Aplicar em:** implementação e revisão, em qualquer mudança de string, constante, enum, assinatura ou regra de permissão.
- **Data:** 2026-10-29 (ampliado em 2026-11-17)

### Só afirmar "não há usos/testes" se a busca rodou sem erro e cobriu todos os diretórios relevantes

- **Por quê:** concluí que nenhum teste citava a frase antiga com base numa busca que falhou, e relatei isso como fato verificado.
- **Evidência:** "qual foi a brecha pros testes nao terem sido rodados?"
- **Fiz:** usei `grep` em `tests` (inexistente), ignorei o aviso `No such file or directory` e escrevi "não achei teste que cite a frase antiga" → **Esperado:** ler os avisos da saída, confirmar que os diretórios existem (`ls`) e, se a busca foi incompleta, dizer isso em vez de afirmar ausência.
- **Aplicar em:** análise, implementação e revisão, sempre que o relato depender de busca no código.
- **Data:** 2026-10-29

### Ler as skills relevantes (ex.: testing) antes de alterar código, mesmo em ajustes pequenos

- **Por quê:** mexi em PHP e front sem carregar a skill `testing`, que diz para usá-la sempre que houver teste ou lint envolvido; com ela eu teria rodado a suíte da área alterada.
- **Evidência:** "por que isso nao foi testado quando alterado? qual foi a brecha pros testes nao terem sido rodados?"
- **Fiz:** li só a `frontend-architecture` e fui direto ao código → **Esperado:** carregar as skills aplicáveis (`testing`, `php-rules`, `erp-constitution` etc.) antes de editar, conforme o `CLAUDE.md`.
- **Aplicar em:** implementação, incluindo ajustes pequenos de texto.
- **Data:** 2026-10-29

### Ao entregar um bloco, antecipar as perguntas de verificação: o que foi preservado, como os termos do usuário aparecem no código e o texto/link do que foi publicado

- **Por quê:** o usuário precisou perguntar uma a uma o que deveria estar no relato de entrega (7 perguntas na mesma sessão).
- **Evidência:** "O acesso rápido seria o atalho?", "E qual é o comentário que você criou?", "E o comentário da task como ficou?"
- **Fiz:** relatei só o que mudou → **Esperado:** dizer também o que ficou igual (ex.: parâmetros e UTM preservados), ligar os termos do usuário aos nomes do código ("acesso rápido" = atalho) e mostrar o texto e o link de comentários ou PRs publicados.
- **Aplicar em:** fim de cada bloco de implementação, revisão e publicação (comentário, status, PR).
- **Data:** 2026-11-09

### Em mudança de UI, decidir com o usuário onde o elemento novo fica antes de implementar

- **Por quê:** a posição de um campo depende da relação de negócio entre os campos ("uma impacta na outra"), algo que o código não mostra; posicionar sem perguntar gerou retrabalho.
- **Evidência:** "Faria sentido ao lado do vencimento?" e "poderia por ao lado da categoria entao? já que uma impacta na outra"
- **Fiz:** coloquei o campo Competência ao lado da Ocorrência sem perguntar; foram 3 posições e cerca de 12 edições descartadas → **Esperado:** na Rodada de decisão, uma pergunta sobre a posição, com a recomendação baseada nos campos relacionados no negócio.
- **Aplicar em:** análise (Rodada de decisão) e implementação de front, em campo, botão ou coluna novos.
- **Data:** 2026-11-10

### Em qualquer task, cada item de Decisões cita o sintoma ou critério do relato que resolve; o que não se liga ao relato vira pergunta ou Deixado de fora

- **Por quê:** ampliar a correção para fluxos vizinhos (outra API, outro canal) gerou trabalho implementado, testado e descartado; o usuário prefere avisar o time sobre o resto a misturá-lo no bug.
- **Evidência:** "Acredito que valha removermos as alterações da API v3. Não sei se faz sentido envolvermos o bug atual nisso." e "O que isso está relacionado as solicitações do bug?"
- **Fiz:** incluí nas Decisões o passo 5 (`setPossuiCompetencia(1)` nos DTOs da API v3/agendamento da Conta Digital) e implementei com testes → **Esperado:** ligar cada passo ao relato; o caso irmão fora do fluxo relatado vai para Deixado de fora (ou uma pergunta na Rodada de decisão), com o motivo.
- **Ampliação (2026-11-18, retro fin-25420):** caso irmão achado na revisão (o mesmo defeito em código que já existia) vira pergunta antes de qualquer edição; sem decisão, não se mexe nele nem vai para Deixado de fora em silêncio. Evidência: "Vamos alterar apenas o que estamos mexendo no momento". Fiz: corrigi a injeção de SQL também no `obterDocumentosOrigens`, que já existia, junto com o método novo → Esperado: perguntar.
- **Aplicar em:** análise (Decisões e Rodada de decisão) e revisão (escopo extra), em bugs, features e refactors.
- **Data:** 2026-11-12 (ampliado para qualquer task em 2026-11-17, retro fin-23957: mudança no `IntegracaoModulosUsuarioController` sem ligação com o relato, questionada 3 vezes — "por que essa linha foi alterada?" — e removida)

### Uma mudança (etapa ou problema da issue) por PR; etapas diferentes vão em branches e PRs separados

- **Por quê:** é o padrão do time; juntar mudanças no mesmo PR gerou revert, cherry-pick, sub-issues e PRs novos.
- **Evidência:** "vamos separar os PRs das mudanças 1 e 3 para seguir o padrão do time que temos de uma mudança por PR"
- **Fiz:** abri um PR com as Etapas 1 e 3 juntas → **Esperado:** um PR por mudança; se a issue tiver mais de um problema, perguntar na Rodada de decisão como dividir em branches e PRs antes de implementar.
- **Aplicar em:** análise (Rodada de decisão, em issue com mais de um problema), commit e PR.
- **Data:** 2026-11-17

### Runner de UI (Playwright) roda um cenário por vez, visível no navegador do host e com avanço passo a passo

- **Por quê:** rodar em paralelo e sem tela travou a máquina, e o usuário não conseguia acompanhar nem gravar os vídeos do PR.
- **Evidência:** "precisamos rodar 1 teste por vez", "não consigo acompanhar o que está sendo feito", "a tela parece que nao abre... não consigo utilizar"
- **Fiz:** rodei os cenários Playwright em paralelo e headless no container; depois, o Chrome do container via X11 piscava. O runner foi refeito 3 vezes → **Esperado:** um cenário por vez, no Chrome do host, com avanço manual entre os passos.
- **Aplicar em:** validação manual e gravação dos vídeos do PR, sempre que houver runner de UI.
- **Data:** 2026-11-23
