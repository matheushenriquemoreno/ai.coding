# create-implementation-plan

Transforma um PRD aprovado — com ou sem design técnico aprovado — em um plano
de execução claro, ordenado e verificável. A skill divide o trabalho em fases
(como tracer bullet, regra principal, integrações e robustez), cria uma
tarefa atômica detalhada para cada requisito, valida a cobertura bidirecional
entre requisitos e tarefas e inicializa o estado de implementação.

É a etapa mais rigorosa antes do código: garante que a intenção do usuário
virou trabalho executável sem perder requisitos, criar escopo indevido ou
deixar dependências ocultas.

## Quando usar

Depois de o PRD estar `Aprovado` (e o design técnico também, quando existir).
É a etapa obrigatória que antecede qualquer implementação no fluxo principal.

**Pré-requisitos:**

- `PRODUCT-REQUIREMENTS.md` em status `Aprovado`.
- `TECHNICAL-DESIGN.md` em status `Aprovado`, quando o artefato existir.
  Se o design foi dispensado, o plano registra as premissas técnicas mínimas
  que o substituem.

Não é a skill para requisitos de produto (`create-prd`), arquitetura
(`create-technical-design`), escrever código (`implement`) ou validar a
entrega (`review`).

## Artefatos produzidos

```text
.specs/<slug-da-feature>/
├── IMPLEMENTATION-PLAN.md            # índice executivo: fases, ordem, marcos
└── fases/
    ├── fase-01-<nome-da-fase>.md     # tarefas e critérios da fase (fonte de verdade)
    ├── fase-02-<nome-da-fase>.md
    └── IMPLEMENTATION-STATE.md       # estado inicial — atualizado pelo implement
```

O plano é a fonte de verdade para a **ordem** da execução; cada arquivo de
fase é a fonte de verdade para **suas tarefas e critérios de conclusão**.

## Posição no fluxo SDD

```text
create-prd → (create-technical-design, opcional) → create-implementation-plan → implement → review
```

Cada tarefa carrega os IDs dos requisitos do PRD e as decisões do design
(`DEC-NN`) que implementa, mantendo a cadeia de rastreabilidade requisito →
decisão → tarefa → código → teste → review. A skill `implement` consome o
plano aprovado executando uma fase por vez.
