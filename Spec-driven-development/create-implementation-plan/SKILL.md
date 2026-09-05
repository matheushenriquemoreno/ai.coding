---
name: create-implementation-plan
description: >
  Transforma um PRD aprovado — com ou sem design técnico aprovado — em um
  plano de execução claro, ordenado e verificável: fases organizadas em
  arquivos próprios dentro de fases/, tarefas atômicas detalhadas em formato
  textual, com requisitos e decisões associadas, testes, critérios objetivos
  de conclusão e estado de implementação inicial. Use SEMPRE que o usuário
  pedir plano de implementação, planejar a execução de uma feature, dividir o
  trabalho em fases e tarefas, ou quando PRD e design estiverem aprovados e
  for hora de preparar o código. Exige PRODUCT-REQUIREMENTS.md em status
  Aprovado e, quando o artefato existir, TECHNICAL-DESIGN.md também Aprovado.
  Não use para requisitos de produto (create-prd), arquitetura
  (create-technical-design), escrever código (implement) ou validar a entrega
  (review).
---

# Criar Plano de Implementação

## Objetivo

Transformar um PRD completo, com ou sem design técnico, em um plano de
execução claro, ordenado e verificável.

Esta é a etapa mais rigorosa antes do código: ela precisa garantir que a
intenção do usuário foi convertida em trabalho executável sem perder
requisitos, criar escopo indevido ou deixar dependências ocultas. Ambiguidade
que chega ao código custa muito mais caro que a mesma ambiguidade resolvida
aqui.

Separação de responsabilidades: o `IMPLEMENTATION-PLAN.md` é a fonte de verdade
para a **ordem geral da execução**; cada arquivo de fase é a fonte de verdade
para **suas tarefas e critérios de conclusão**. O plano não redesenha
arquitetura e não cria requisitos.

## Quando usar e roteamento

| Situação | Encaminhe para |
|----------|----------------|
| PRD inexistente, incompleto ou em `Rascunho`/`Em revisão` | `create-prd` |
| Contradição técnica no design que impede o planejamento | `create-technical-design` — só continue com o design aprovado |
| Executar as tarefas do plano | `implement` |
| Validar a implementação contra os artefatos | `review` |

## Pré-requisitos

- `.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md` em status `Aprovado`.
- `.specs/<slug-da-feature>/TECHNICAL-DESIGN.md` em status `Aprovado`, quando
  esse artefato existir.

Quando o design técnico for dispensado, o plano registra no lugar dele as
premissas técnicas mínimas, as restrições observadas no projeto e os riscos
que normalmente seriam detalhados no design — sem, com isso, virar um design
completo. O plano continua responsável por sequenciar a execução.

## Plano sobre PRD revisado (reentrada)

Quando o PRD for materialmente revisado depois da aprovação, o plano aprovado
fica desatualizado nos pontos amarrados aos requisitos que mudaram. Não
replaneje do zero: revise incrementalmente.

1. Leia o histórico do PRD (e do design, quando existir) e liste os requisitos
   alterados, novos e removidos.
2. Atualize apenas as tarefas associadas a esses requisitos: tarefas novas
   para requisitos novos (IDs continuando a sequência), ajuste nas
   existentes, remoção registrada das que perderam sentido — sem apagar o
   histórico do que já foi executado.
3. Trabalho já implementado ligado a requisito que mudou não é descartado:
   gere tarefas de ajuste para o código e os testes afetados.
4. A versão revisada do plano substitui a anterior (antiga `Obsoleto`), com os
   arquivos de fase atualizados na mesma mudança e o histórico registrando o
   que mudou.
5. Revalide a cobertura bidirecional com o PRD atualizado, revalide com o
   solicitante e reaprove o plano — o Gate 3 vale novamente — antes de a
   execução continuar.

## Fluxo de trabalho

### Passo 1 — Ler os artefatos e o projeto

1. Leia o PRD: requisitos (IDs e prioridades), critérios de aceitação,
   restrições, escopo, não objetivos e perguntas em aberto.
2. Leia o design, quando existir: decisões (`DEC-NN`), componentes, contratos,
   riscos e matriz de rastreabilidade.
3. Observe o projeto: comandos de build e teste já adotados, convenções e
   padrões existentes. As verificações do plano usam as validações que o
   próprio projeto já pratica — não invente comandos ou processos novos.
4. Confirme escopo, prioridades, critérios de aceitação e restrições. Se algo
   divergir entre os artefatos, resolva pelo roteamento antes de planejar.

### Passo 2 — Delegação do planejamento (opcional)

Quando o PRD tiver muitos requisitos, componentes ou dependências, delegue a
quebra preliminar em tarefas e a verificação de cobertura a um subagente —
sempre que houver suporte e a tarefa puder ser delimitada com clareza.

**Informe ao subagente:** objetivo; escopo do planejamento; artefatos de
entrada (PRD e design); resultado esperado; evidências a apresentar;
limitações e perguntas que devem permanecer em aberto.

**Espere de volta:** relação de requisitos a tarefas com dependências,
proposta de fases e ordenação, riscos e critérios de conclusão preliminares,
gaps de cobertura apontados.

Limites da delegação:

- O subagente não define o escopo e não aprova o plano.
- O agente principal revisa a sequência, remove tarefas fora do escopo e
  aprova o plano final.
- A síntese substitui o conteúdo bruto.
- Sem suporte a subagentes, execute o planejamento de forma sequencial.

### Passo 3 — Construção do plano

1. Identifique dependências, riscos, integrações e pontos de incerteza.
2. Defina a menor entrega ponta a ponta que prove o caminho principal — o
   *tracer bullet* da primeira fase, quando fizer sentido para o projeto.
3. Divida o trabalho em fases e tarefas atômicas, ordenadas por dependência
   (veja "Organização das fases" e "Estrutura de uma tarefa").
4. Associe cada tarefa aos requisitos que implementa (IDs do PRD) e às
   decisões técnicas que segue (`DEC-NN` do design ou premissa do plano).
5. Defina testes, verificações e critérios de conclusão para cada tarefa e
   fase, derivados dos critérios de aceitação — testando junto com o
   comportamento, nunca numa fase genérica no final.
6. Inclua tratamento de erros, casos de borda, segurança e operação quando
   estiverem no escopo — como tarefas, não como intenção solta.
7. Defina marcos, dependências externas, riscos e estratégia de reversão
   quando aplicável.
8. Valide a **cobertura bidirecional**: todo requisito obrigatório (Essencial
   ou Importante) associado a pelo menos uma tarefa; todo requisito Desejável
   com tarefa ou registrado explicitamente como adiado nesta versão; toda
   tarefa associada a um requisito, a um critério de aceitação ou a uma
   necessidade técnica do design. Requisito sem tarefa e sem adiamento
   registrado é gap; tarefa sem requisito é escopo indevido.
9. Revise o plano contra decisões de produto escondidas: cada tarefa precisa
   ser executável sem exigir nova decisão de produto. Se a execução depender
   de decidir comportamento, volte ao `create-prd`.

**Checagem interna antes de redigir.** Responda sem inventar nada; se qualquer
resposta exigir invenção, o planejamento não terminou:

- Todo requisito obrigatório tem tarefa — e todo Desejável tem tarefa ou adiamento registrado?
- Toda tarefa rastreia para requisito, critério de aceitação ou necessidade técnica?
- As dependências estão explícitas e sem ciclos?
- Cada fase tem critério de conclusão claro?
- O plano declara o design dispensado e as premissas que o substituem (quando for o caso)?

### Passo 4 — Redação dos artefatos

Na mesma pasta da feature, produza três saídas:

1. **`IMPLEMENTATION-PLAN.md`** — índice executivo **limpo**: objetivo geral,
   estratégia de execução, lista ordenada de fases com links, dependências e
   ordem entre fases, marcos de entrega, riscos e verificações gerais. Tarefas
   e critérios detalhados **não** ficam aqui — pertencem aos arquivos de fase.
2. **`fases/fase-<numero>-<nome-da-fase>.md`** — um arquivo por fase, com o
   número em dois dígitos (ex.: `fase-01-tracer-bullet.md`,
   `fase-02-regra-principal.md`). Fonte de verdade das tarefas e critérios da
   fase.
3. **`fases/IMPLEMENTATION-STATE.md`** — estado inicial: todas as fases e
   tarefas `Pendente`, nenhuma fase ativa. A skill `implement` atualiza este
   arquivo conforme executa.

O plano nasce em `Rascunho`; os arquivos de fase nascem `Pendente`.

### Passo 5 — Revisão com o solicitante

Atualize o status para `Em revisão` e apresente o plano com a lista de fases e
a cobertura requisitos ↔ tarefas. Pergunte:

- As fases estão na ordem certa? Alguma dependência mal colocada?
- Alguma tarefa mistura comportamentos diferentes?
- Os critérios de conclusão são objetivos?
- Alguma tarefa está fora do escopo do PRD?

Feedback que revelar gap ou contradição: volte ao passo 3 (ou redirecione para
`create-prd` / `create-technical-design` conforme a natureza) e repita.

Marque `Aprovado` somente quando todas as tarefas, dependências, testes e
critérios de conclusão estiverem definidos (Gate 3 do fluxo). Quando uma nova
versão do plano substituir a atual, marque a antiga como `Obsoleto` — e os
arquivos de fase afetados devem ser atualizados na mesma mudança.

### Passo 6 — Encaminhamento

Ao concluir, informe as saídas e a próxima etapa:

```text
Plano criado em .specs/<slug-da-feature>/IMPLEMENTATION-PLAN.md
Fases em .specs/<slug-da-feature>/fases/
Estado inicial em .specs/<slug-da-feature>/fases/IMPLEMENTATION-STATE.md

Próxima etapa:
- implement — executa uma fase por vez, sempre a próxima pendente
```

## Organização das fases

Cada fase entrega uma **capacidade demonstrável** ou uma **redução objetiva de
risco**. A progressão recomendada, quando aplicável ao projeto:

1. **Fase 1 — Tracer bullet:** o menor fluxo ponta a ponta que comprova a
   abordagem.
2. **Fase 2 — Regra principal:** comportamento central, validações e fluxos de erro.
3. **Fase 3 — Integrações:** comunicação com sistemas externos ou processamento
   assíncrono.
4. **Fase 4 — Robustez:** casos de borda, desempenho, segurança e
   compatibilidade.
5. **Fase final — Preparação:** verificações de operação, documentação e
   prontidão para entrega.

Regras:

- Testes e verificações fazem parte da fase que cria o comportamento.
- Trabalhos pequenos podem ter uma única fase; não crie fases artificiais para
  aumentar o detalhamento.
- Fases de preparação sem resultado verificável devem ser evitadas ou
  justificadas.
- Uma fase é executada por vez e cada fase concluída passa pelo `review`
  antes de a próxima começar; a regra é registrada no
  `IMPLEMENTATION-STATE.md`, que aponta a fase ativa.

## Estrutura de uma tarefa

Cada tarefa é uma subseção ou um bloco numerado **dentro do arquivo da fase** —
nunca uma linha de tabela, que não comporta o detalhe necessário e empurra a
tarefa para o vago "implementar a funcionalidade".

A descrição precisa orientar a implementação sem exigir novas decisões de
produto. Cada tarefa contém:

- **Identificador único** no escopo da feature (`T01`, `T02`, ... sequenciais,
  sem reiniciar por fase — o estado e o `implement` referenciam tarefas por ID).
- **Resultado esperado** — o que passa a existir ou a acontecer.
- **Requisitos relacionados** — IDs do PRD.
- **Referência ao design** — `DEC-NN`/seção do design técnico, ou a premissa do
  plano quando o design foi dispensado.
- **Dependências** — IDs de tarefas ou "nenhuma".
- **Parte do sistema afetada** — componentes, módulos ou arquivos previstos.
- **Testes e verificações** — como validar, derivado dos critérios de aceitação.
- **Critérios objetivos de conclusão** — condições verificáveis para marcar
  como concluída.
- **Riscos ou premissas** — quando houver.

Uma tarefa é pequena o suficiente para ser executada, validada e marcada como
concluída **sem misturar comportamentos diferentes**. Se ela cobre validação,
persistência e permissões, são três tarefas.

## Templates

**`IMPLEMENTATION-PLAN.md`:**

```markdown
# Plano de Implementação — [Nome da feature]

| Status       | Rascunho    |
|--------------|-------------|
| Created      | YYYY-MM-DD  |
| Last Updated | YYYY-MM-DD  |

PRD de referência: `.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md` (Aprovado)
Design técnico: `.specs/<slug-da-feature>/TECHNICAL-DESIGN.md` (Aprovado)

[Quando o design foi dispensado, substitua a linha acima por:]
Design técnico: dispensado. Premissas no lugar: [premissas técnicas mínimas,
restrições observadas e riscos relevantes, de forma objetiva]

## Histórico de atualizações

| Data       | Alteração      |
|------------|----------------|
| YYYY-MM-DD | Versão inicial |

## Objetivo geral da implementação

[O que estará entregue quando todas as fases terminarem — uma ou duas frases.]

## Estratégia de execução

[Como o trabalho foi organizado e por quê: tracer bullet primeiro, fases por
capacidade, risco antecipado etc.]

## Fases

| #  | Fase | Arquivo | Status |
|----|------|---------|--------|
| 01 | [nome] | [fase-01-nome-da-fase.md](fases/fase-01-nome-da-fase.md) | Pendente |
| 02 | [nome] | [fase-02-nome-da-fase.md](fases/fase-02-nome-da-fase.md) | Pendente |

## Dependências e ordem entre as fases

[Qual fase precede qual e por quê. Sem ciclos.]

## Marcos de entrega

- Marco 1 — [fase(s) concluída(s) e aprovadas em review]: [capacidade demonstrável resultante]

## Riscos e verificações gerais

- [Risco que atravessa fases] — [como será verificado]

## Perguntas que bloqueiam a implementação

| Pergunta | Por que bloqueia | Status |
|----------|------------------|--------|
| [pergunta] | [impacto] | Aberta / Resolvida |
```

**Arquivo de fase (`fases/fase-01-....md`):**

```markdown
# Fase 01 — [Nome da fase]

| Status       | Pendente   |
|--------------|------------|
| Created      | YYYY-MM-DD |
| Last Updated | YYYY-MM-DD |

**Objetivo e resultado esperado:** [o que esta fase entrega de demonstrável]
**Capacidade ou fluxo coberto:** [qual caminho do sistema ela completa]
**Requisitos relacionados:** [IDs do PRD cobertos pela fase]
**Dependências externas:** [se houver; senão, "nenhuma"]

## Tarefa T01 — [resultado esperado em uma frase]

[Parágrafo textual com o comportamento esperado, detalhado o suficiente para
orientar a implementação sem decisão de produto nova.]

- **Requisitos relacionados:** [IDs]
- **Referência ao design:** [DEC-NN / seção / premissa do plano]
- **Dependências:** [nenhuma | IDs de tarefas]
- **Parte do sistema afetada:** [componentes, módulos, arquivos previstos]
- **Testes e verificações:** [como validar, derivado dos critérios de aceitação]
- **Critérios de conclusão:** [condições objetivas e verificáveis]
- **Riscos ou premissas:** [quando houver]

## Tarefa T02 — ...

## Orientações de implementação

[Decisões de "como" que eliminam ambiguidade. Exemplos de código entram aqui
quando forem necessários para esclarecer o comportamento — sem substituir os
critérios de aceitação.]

## Testes e verificações da fase

[Verificação completa da fase, além das verificações por tarefa — inclui os
comandos e validações que o projeto já adota.]

## Critérios de aceitação da fase

1. [Critério objetivo que caracteriza a fase como concluída]

## Riscos, premissas e dependências externas da fase

- [Risco ou premissa — e o que fazer se a premissa cair]
```

**`fases/IMPLEMENTATION-STATE.md` (estado inicial):**

```markdown
# Estado da Implementação — [Nome da feature]

| Status       | Pendente   |
|--------------|------------|
| Created      | YYYY-MM-DD |
| Last Updated | YYYY-MM-DD |

## Fase ativa

Nenhuma — implementação não iniciada.

## Fases

| #  | Fase | Arquivo | Status | Concluída em |
|----|------|---------|--------|--------------|
| 01 | [nome] | fases/fase-01-nome-da-fase.md | Pendente | — |

## Tarefas

| ID  | Fase | Status | Evidências |
|-----|------|--------|------------|
| T01 | 01 | Pendente | — |

## Bloqueios e desvios

Nenhum.
```

Status de fase e de estado: `Pendente`, `Em execução`, `Concluída`/`Concluído`,
`Bloqueada`/`Bloqueado` — o gênero acompanha o que está sendo rastreado (fase /
estado). Quem executa e atualiza este arquivo é a skill `implement`.

## Regras de qualidade

**Cobertura bidirecional:**

- [ ] Todo requisito obrigatório (Essencial/Importante) está associado a pelo menos uma tarefa; todo Desejável tem tarefa ou adiamento registrado
- [ ] Toda tarefa está associada a requisito, critério de aceitação ou necessidade técnica do design
- [ ] Nenhuma tarefa introduz requisito novo (se apareceu, volte ao `create-prd`)

**Ordenação e dependências:**

- [ ] Dependências explícitas e sem ciclos
- [ ] Cada fase informa como será considerada concluída
- [ ] A primeira fase prova o caminho principal quando isso fizer sentido
- [ ] Testes e verificações acompanham suas fases — não existe "fase de testes" no final

**Documento:**

- [ ] O `IMPLEMENTATION-PLAN.md` é apenas índice executivo — tarefas e critérios estão nos arquivos de fase
- [ ] O plano declara o design dispensado e as premissas que o substituem, quando for o caso
- [ ] Riscos e perguntas que bloqueiam a implementação estão apontados
- [ ] O plano é executável sem decisões de produto escondidas
- [ ] O plano só recebe status `Aprovado` com tarefas, dependências, testes e critérios definidos (Gate 3)

## Erros comuns

**Tarefa como linha de tabela**
Errado: uma tabela "ID | Descrição | Status" onde a descrição cabe em uma
linha. Tabela não comporta detalhe, e o detalhe vira "implementar a
funcionalidade".
Certo: bloco textual na fase com os nove campos da tarefa.

**Plano virando um segundo design**
Errado: o plano detalhar arquitetura, contratos e escolhas além do que o design
registrou.
Certo: o plano sequencia. Decisão técnica nova que apareceu no planejamento
volta ao `create-technical-design` — ou entra como premissa sinalizada, com
risco.

**Fase genérica de testes no final**
Errado: "Fase 5: testes e ajustes".
Certo: teste e verificação fazem parte da fase que cria o comportamento; fase
final é preparação para entrega, com resultado verificável próprio.

**Cobertura só de ida**
Errado: conferir que toda tarefa aponta para um requisito e parar por aí —
requisito Essencial sem tarefa passa batido.
Certo: validar as duas direções, requisito → tarefa e tarefa → requisito.

**Tarefa que mistura comportamentos**
Errado: "Implementar o cadastro completo com validações e permissões".
Certo: uma tarefa, um comportamento — cada um executável, validável e
concluível isoladamente.

**Fases artificiais**
Errado: dividir um trabalho pequeno em cinco fases, ou abrir "Fase 0: preparação"
sem resultado verificável.
Certo: fase entrega capacidade demonstrável ou reduz risco objetivo; trabalho
pequeno tem fase única.
