# SDD — Skills de Desenvolvimento Orientado por Especificações

Conjunto de 6 skills que implementam um fluxo de Spec-Driven Development: a
implementação só começa depois que o problema, os requisitos e o plano de
execução estão claros — e o trabalho só é concluído depois de uma revisão
independente contra a especificação.

Fonte: `SDD/Ideial-inicial-v2.md` (especificação do fluxo).
Validação: `SDD/VALIDACAO-SKILLS.md`.

## As 6 skills

| Skill | Papel | Obrigatoriedade |
|-------|-------|-----------------|
| `create-prd` | Transforma ideia em requisitos claros e verificáveis | Obrigatória — porta de entrada |
| `create-technical-design` | Define arquitetura, tecnologias e decisões | Opcional — recomendada para integrações, migrações, alto risco ou múltiplos componentes |
| `create-implementation-plan` | Divide requisitos em fases e tarefas executáveis | Obrigatória antes do código |
| `implement` | Executa o plano, uma fase e uma tarefa por vez | Obrigatória — não escreve código fora do plano |
| `review` | Valida independentemente a entrega contra os artefatos | Obrigatória para concluir o trabalho (Gate 5) |
| `fix-bug` | Investiga e corrige defeitos com causa raiz comprovada | Fluxo alternativo de bugs |

Todas em português do Brasil, genéricas (independem de editor, agente ou
ferramenta) e portáteis entre projetos.

## Fluxo principal

```mermaid
flowchart LR
    A[create-prd] --> B{Design técnico necessário?}
    B -->|Sim| C[create-technical-design]
    B -->|Não| D[create-implementation-plan]
    C --> D
    D --> E[implement - fase atual]
    E --> F[review - obrigatório ao fim da fase]
    F -->|Fase aprovada e restam fases| E
    F -->|Última fase aprovada| G[Trabalho concluído]
    F -->|Requisito incompleto ou contraditório| A
    F -->|Decisão ou arquitetura inadequada| C
    F -->|Ordem ou detalhamento insuficiente| D
    F -->|Defeito na solução implementada| E
    F -->|Comportamento que caracteriza bug| H[fix-bug]
    H --> F
```

O `review` encerra **cada** fase — a próxima só começa com o veredito da fase
atual `Aprovado` (ou `Aprovado com ressalvas` com os achados aceitos). Na última
fase, o veredito conclui o trabalho (Gate 5).

## Como usar as skills em conjunto

Cada etapa consome o artefato da etapa anterior **somente quando ele está
`Aprovado`**. As skills se recusam a prosseguir (e redirecionam) quando o
pré-requisito não está atendido — isso é o gate do fluxo, não burocracia.

### 1. `create-prd` — da ideia aos requisitos

**Quando acionar:** nova feature, novo produto ou mudança relevante de
comportamento. Ex.: *"quero adicionar controle de check-in nos meus agendamentos"*.

**O que acontece:** a skill coleta contexto no projeto (código, `.specs/`,
documentação), conduz uma **entrevista iterativa** — um assunto por vez, sem
inventar nada — e só então redige o PRD, revisa com você e marca `Aprovado`
quando os gaps críticos estiverem resolvidos.

**Produz:** `.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md` — requisitos com
ID (`CHECK-01`), prioridade (Essencial/Importante/Desejável), escopo (dentro,
fora, adiado), critérios de aceitação, premissas e perguntas em aberto.

**Gate 1:** problema, escopo, requisitos, critérios de aceitação e perguntas
críticas definidos; status `Aprovado`.

### 2. `create-technical-design` — opcional

**Quando acionar:** quando você pedir ("me faça o design técnico disso") ou
quando a mudança envolver integrações, migrações, alto risco ou múltiplos
componentes. Em mudanças pequenas, pode ser dispensada.

**O que acontece:** lê o PRD aprovado, investiga a arquitetura existente,
entrevista apenas sobre **lacunas técnicas** (não repete a entrevista de
produto) e define componentes, tecnologias com responsabilidade e motivo,
contratos, dados e decisões com trade-offs.

**Produz:** `.specs/<slug-da-feature>/TECHNICAL-DESIGN.md` — decisões com ID
(`DEC-01`) e matriz de rastreabilidade ligando cada requisito à parte do
design que o atende.

**Gate 2:** arquitetura, tecnologias, riscos e rastreabilidade definidos;
status `Aprovado`.

### 3. `create-implementation-plan` — dos requisitos ao plano

**Pré-requisitos:** PRD `Aprovado` (+ design `Aprovado`, quando existir). Sem
isso, a skill manda de volta para a etapa faltante.

**O que acontece:** valida a cobertura bidirecional requisitos ↔ tarefas
(nenhum requisito sem tarefa, nenhuma tarefa sem origem), divide em fases que
entregam capacidade demonstrável e cria tarefas atômicas detalhadas.

**Produz (3 artefatos):**

```text
.specs/<slug-da-feature>/
├── IMPLEMENTATION-PLAN.md          # índice executivo: fases, ordem, marcos
└── fases/
    ├── fase-01-<nome>.md           # tarefas e critérios (fonte de verdade)
    ├── fase-02-<nome>.md
    └── IMPLEMENTATION-STATE.md     # estado inicial (atualizado pelo implement)
```

**Gate 3:** todas as tarefas, dependências, testes e critérios de conclusão
definidos; status `Aprovado`.

**Fluxo sem design técnico:** o plano registra as premissas técnicas mínimas
no lugar do design ("Design técnico: dispensado. Premissas no lugar: [...]") —
o fluxo segue normalmente.

### 4. `implement` — uma fase por vez

**Quando acionar:** plano `Aprovado` existente. Pode ser acionada várias
vezes — sempre retoma de onde o `IMPLEMENTATION-STATE.md` parou.

**O que acontece:** valida os padrões do projeto antes da primeira tarefa,
depois executa o ciclo por tarefa: prepara → define testes (derivados dos
critérios de aceitação, sem exigir TDD) → implementa a menor alteração
necessária → roda o gate de verificação → registra evidência no estado →
commit atômico (código + testes + estado juntos).

**Regras de ouro:** uma fase por vez (nunca avança silenciosamente — e só
passa à próxima com o `review` da fase atual aprovado), uma tarefa por vez,
nada de melhoria "enquanto estou aqui", teste verde não se compra
enfraquecendo assertivas.

**Gate 4:** tarefas do escopo executadas, estado atualizado, verificações
registradas — e o **`review` da fase** emitido antes de a próxima fase começar.

### 5. `review` — o gate de fase e o gate final

**Quando acionar:** ao fim de **cada** fase implementada (obrigatório, antes
de qualquer fase seguinte); ao concluir o escopo planejado (review final); e
na validação de correção de bug.

**O que acontece:** de preferência delegada a um agente que não implementou,
verifica os 10 pontos obrigatórios (requisitos, critérios, testes, design,
plano, escopo, qualidade, padrões, manutenibilidade, riscos), constrói a
matriz requisito → código → teste → evidência e emite veredito. **O revisor
não corrige código** — registra achados e encaminha.

**Vereditos:**

| Veredito | Condição |
|----------|----------|
| `Aprovado` | Sem bloqueadores nem achados altos |
| `Aprovado com ressalvas` | Sem bloqueadores; demais achados com risco e aceite explícito |
| `Reprovado` | Requisito faltante, verificação falhando, bloqueador ou achado alto sem tratamento |

**Produz:** `.specs/<slug-da-feature>/REVIEW.md` (ou
`.specs/bugs/<slug>-REVIEW.md` no fluxo de bugs), preservando o histórico de
avaliações anteriores.

## Fluxos detalhados

### Fluxo sem design técnico

```text
create-prd → create-implementation-plan → (implement → review) por fase → review final
```

O plano assume as premissas técnicas mínimas. Para mudanças pequenas e de
baixo risco, é o caminho normal.

### Review por fase (obrigatório)

Cada fase concluída passa **obrigatoriamente** pelo `review` antes de a
próxima começar — não é só para mudanças de alto risco. Aprovada a fase, o
`review` manda **de volta ao `implement`** para a próxima fase pendente;
aprovada a última fase, o veredito **conclui o trabalho** (Gate 5). Aprovação
de fase não é "trabalho concluído" — só a última encerra o escopo.

### Reprovação no review — para onde cada problema volta

| Problema encontrado | Volta para |
|---------------------|-----------|
| Requisito incompleto ou contraditório | `create-prd` |
| Decisão ou arquitetura inadequada | `create-technical-design` |
| Ordem ou detalhamento insuficiente | `create-implementation-plan` |
| Defeito na solução implementada | `implement` |
| Comportamento que caracteriza bug | `fix-bug` |

Um resultado reprovado **sempre** volta para a etapa que originou o problema —
nunca é corrigido em silêncio durante a própria revisão.

### Ciclo de retrabalho — requisito incompleto ou contraditório

Quando o `review` reprova por requisito, o `create-prd` é reacionado em **modo
revisão**: entrevista só sobre o gap apontado pelo achado, atualização dos
requisitos afetados (IDs novos continuam a sequência; removidos ficam no
histórico) e reclassificação do alcance da mudança:

- **Editorial** (texto, sem mudar comportamento/escopo): só o histórico do
  PRD muda; nada a jusante é revisitado.
- **Material** (requisito novo, alterado ou removido): desencadeia a
  **cascata de invalidação** — cada artefato a jusante volta a estado não
  aprovado até ser revisitado e reaprovado:

```text
create-prd (revisão) → Gate 1
  → create-technical-design revisita matriz e DEC-NN dos requisitos mudados → Gate 2
    → create-implementation-plan atualiza as tarefas afetadas
      (plano antigo vira Obsoleto, fases na mesma mudança) → Gate 3
      → implement ajusta código/testes via tarefas novas; estado registra desvios
```

A rastreabilidade por IDs torna a cascata cirúrgica: só o que está amarrado
aos requisitos mudados é revisitado — trabalho já validado para requisitos
intactos permanece válido.

### Fluxo de bugs

```text
relato do bug → fix-bug → review → bug fechado
```

O `fix-bug` registra esperado vs. observado, reproduz de forma determinística,
testa hipóteses uma variável por vez, confirma a causa raiz com evidência (sem
causa confirmada, o bug fica `Bloqueado` e o comportamento não muda), aplica a
menor correção e valida com teste de regressão que **falha antes e passa
depois**.

Se a investigação revelar que o "bug" é nova funcionalidade → `create-prd`;
decisão arquitetural → `create-technical-design`.

**Artefatos:** `.specs/bugs/<slug-do-bug>.md` e `<slug-do-bug>-REVIEW.md`.

Ciclo de status do bug: `Em investigação` → `Confirmado` → `Em correção` →
`Resolvido` (ou `Bloqueado`).

## Rastreabilidade ponta a ponta

Cada ID nasce em uma skill e é consumido pela seguinte:

```text
CHECK-01        DEC-01           T01              código + teste       REVIEW.md
(requisito  →   (decisão do  →   (tarefa da   →   (evidência no    →   (veredito com
 no PRD)         design)          plano)           estado)             evidência)
```

- `create-prd` cria os IDs de requisito (`PREFIXO-NN`).
- `create-technical-design` referencia-os na matriz e cria os `DEC-NN`.
- `create-implementation-plan` associa cada tarefa `TNN` aos requisitos e
  decisões que implementa.
- `implement` registra evidência por tarefa no estado.
- `review` fecha o ciclo provando cada requisito com evidência — requisito sem
  evidência é não comprovado.

## Referência rápida

### Gates

| Gate | Condição |
|------|----------|
| 1 — PRD | Problema, escopo, requisitos, critérios e perguntas críticas definidos; `Aprovado` |
| 2 — Design | Arquitetura, tecnologias, riscos e rastreabilidade definidos; `Aprovado` |
| 3 — Plano | Tarefas, dependências, testes e critérios de conclusão definidos; `Aprovado` |
| 4 — Implementação | Tarefas executadas, estado atualizado, verificações registradas |
| 5 — Review | Veredito `Aprovado` ou `Aprovado com ressalvas` aceitas |

### Status por artefato

| Artefato | Status |
|----------|--------|
| PRD, design técnico, plano | `Rascunho` → `Em revisão` → `Aprovado` (`Obsoleto` ao ser substituído) |
| Fase | `Pendente` → `Em execução` → `Concluída` / `Bloqueada` |
| Estado da implementação | `Pendente` → `Em execução` → `Concluído` / `Bloqueado` |
| Review | `Não iniciado` → `Em revisão` → `Aprovado` / `Aprovado com ressalvas` / `Reprovado` |
| Bug | `Em investigação` → `Confirmado` → `Em correção` → `Resolvido` / `Bloqueado` |

### Frases que acionam cada skill

| Skill | Exemplos de pedido |
|-------|--------------------|
| `create-prd` | "quero criar/documentar os requisitos de X", "refina essa ideia", "novo produto/projeto" |
| `create-technical-design` | "faz o design técnico", "como vamos implementar o PRD", "documento de arquitetura" |
| `create-implementation-plan` | "planeja a implementação", "quebra em fases/tarefas", "quero o plano do PRD X" |
| `implement` | "implementa a próxima fase", "executa o plano", "continua a implementação" |
| `review` | "revisa o que foi implementado", "valida a entrega contra o PRD" |
| `fix-bug` | "tem um bug em X", "isso não funciona como deveria", "erro em Y" |

## Regras de ouro do fluxo

1. **Nenhum gate é pulado.** Artefato em `Rascunho` não é especificação
   aprovada — a etapa seguinte se recusa a consumi-lo.
2. **Nada é inventado.** Informação desconhecida vira pergunta em aberto;
   ambiguidade que muda o resultado bloqueia; a que não bloqueia vira premissa
   com risco.
3. **Escopo é lei.** Melhoria descoberta vira trabalho futuro ou nova demanda —
   nunca entra na entrega atual em silêncio.
4. **Toda alteração tem origem rastreável.** Requisito → decisão → tarefa →
   código → teste → review.
5. **Cada fase termina em review.** Nenhuma fase seguinte começa sem o review
   da atual aprovado; o trabalho só termina com o veredito final do `review`
   (Gate 5) — implementação não é entrega.
6. **Problema volta para a etapa de origem.** Nunca é mascarado com ajuste em
   outra etapa.
