# create-technical-design

Define a solução técnica de uma feature cujo PRD já está aprovado: arquitetura
e componentes, tecnologias com responsabilidade e motivo, fluxo de dados,
contratos, modelo de dados, requisitos transversais (segurança, desempenho,
observabilidade, resiliência) e decisões com alternativas e trade-offs. A skill
mantém uma matriz de rastreabilidade que liga cada requisito do PRD à parte do
design que o atende.

## Quando usar

Esta skill é **opcional** no fluxo. Recomendada quando a mudança envolver:

- Integrações com sistemas externos.
- Migrações de dados.
- Alto risco ou decisões arquiteturais relevantes.
- Múltiplos componentes que precisam ser coordenados.

Em mudanças pequenas e de baixo risco, ela pode ser dispensada — o plano de
implementação registrará as premissas técnicas mínimas no lugar do design.

**Pré-requisito:** `PRODUCT-REQUIREMENTS.md` em status `Aprovado`. Sem isso,
o trabalho volta para `create-prd`.

Não é a skill para requisitos de produto (`create-prd`), para planejar fases e
tarefas (`create-implementation-plan`) ou para escrever código (`implement`).

## Artefato produzido

`.specs/<slug-da-feature>/TECHNICAL-DESIGN.md`

O design técnico é a fonte de verdade para arquitetura e decisões técnicas. Ele
responde como a solução será estruturada e quais escolhas técnicas a suportam —
e sobrevive a mudanças de biblioteca ou framework.

## Posição no fluxo SDD

```text
create-prd → (create-technical-design, opcional) → create-implementation-plan → implement → review
```

O plano de implementação consome o design quando ele existir e estiver
`Aprovado`; as decisões registradas aqui (`DEC-NN`) são referenciadas nas
tarefas do plano, mantendo a rastreabilidade requisito → decisão → tarefa.
