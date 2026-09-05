# create-prd

Transforma uma ideia, necessidade ou solicitação de mudança em um PRD
(Product Requirements Document) claro, completo e verificável. A skill primeiro
coleta contexto no próprio projeto (código, documentação e artefatos
existentes), depois conduz uma entrevista iterativa com o usuário para remover
ambiguidades e descobrir gaps, e só então redige, revisa e aprova o documento.

## Quando usar

- Novos produtos ou projetos.
- Novas funcionalidades em sistemas existentes.
- Alterações relevantes em funcionalidades existentes.
- Refinar uma ideia bruta antes de implementar.

Não é a skill para bugs (use `fix-bug`), decisões de arquitetura (use
`create-technical-design`) ou planejamento da execução (use
`create-implementation-plan`).

## Artefato produzido

`.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md`

O PRD é a fonte de verdade para o problema, o escopo e os requisitos. Ele
responde o que será feito, para quem, por quê e com quais limites — nunca como
implementar.

## Posição no fluxo SDD

```text
create-prd → (create-technical-design, opcional) → create-implementation-plan → implement → review
```

É a porta de entrada do fluxo principal: não exige pré-requisitos. As etapas
seguintes consomem o PRD somente quando ele está no status `Aprovado`.
