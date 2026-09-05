# implement

Executa o plano de implementação aprovado: uma fase por vez, uma tarefa atômica
por vez, com testes derivados dos requisitos e critérios de aceitação, gates de
verificação determinísticos e registro de evidências no estado da
implementação. Antes da primeira tarefa, a skill valida os padrões e convenções
do projeto e os segue durante todo o código.

A estratégia de testes é obrigatória, mas não exige TDD: o foco é cobertura
adequada, verificações reprodutíveis e ausência de regressão.

## Quando usar

Depois de o `IMPLEMENTATION-PLAN.md` estar `Aprovado`. A skill pode ser
executada várias vezes — cada execução retoma a fase ativa ou assume a próxima
fase pendente registrada em `fases/IMPLEMENTATION-STATE.md`.

**Pré-requisitos:**

- `PRODUCT-REQUIREMENTS.md` aprovado.
- `TECHNICAL-DESIGN.md` aprovado, quando existir.
- `IMPLEMENTATION-PLAN.md` aprovado, com fases em `fases/`.
- `fases/IMPLEMENTATION-STATE.md` (criado pela `create-implementation-plan`).

Não é a skill para requisitos (`create-prd`), arquitetura
(`create-technical-design`), planejamento (`create-implementation-plan`),
validação independente da entrega (`review`) ou correção de bugs fora do plano
(`fix-bug`).

## Artefatos consumidos e produzidos

**Consome:** PRD, design técnico (quando existir), plano, arquivos de fase e
estado da implementação.

**Produz:**

- Código implementado e testes com evidências de verificação.
- `fases/IMPLEMENTATION-STATE.md` atualizado (fase ativa, tarefas, evidências,
  desvios e bloqueios).
- Commits atômicos por tarefa quando o projeto usa controle de versão
  (código + testes + estado juntos).

## Posição no fluxo SDD

```text
create-prd → (create-technical-design, opcional) → create-implementation-plan → implement → review
```

A skill executa uma fase por vez, sem avançar silenciosamente para fases
posteriores — e cada fase concluída passa **obrigatoriamente** pelo `review`
antes de a próxima começar. A implementação só é considerada finalizada
depois do `review` final (Gate 5).
