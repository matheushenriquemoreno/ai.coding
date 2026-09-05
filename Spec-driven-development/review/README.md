# review

Avalia de forma independente se a implementação atende ao PRD, ao design
técnico, ao plano e aos critérios de aceitação. Não é só verificar compilação
e testes: é o gate final de conformidade entre especificação, plano e
resultado — com evidência objetiva por requisito, achados classificados por
severidade, veredito e encaminhamento para a etapa responsável.

Sempre que possível, a revisão é delegada a um agente que não participou da
implementação. O revisor não corrige código: registra e encaminha.

## Quando usar

- Ao fim de **cada fase implementada** — review obrigatório antes de qualquer
  fase seguinte (`implement` → `review` → `implement` → ...).
- Ao concluir o escopo planejado (**review final**) — etapa obrigatória antes
  de considerar o trabalho concluído.
- No **fluxo de bugs**, para validar correções do `fix-bug` (reprodução
  original, teste de regressão e eliminação da causa).

**Entradas:** PRD aprovado, design técnico aprovado (quando existir), plano e
fases, estado da implementação, evidências produzidas e convenções do projeto.
No fluxo de bugs, o relatório do bug e as evidências da correção substituem os
artefatos que não se aplicam ao defeito.

## Artefatos produzidos

- Fluxo principal: `.specs/<slug-da-feature>/REVIEW.md`
- Fluxo de bugs: `.specs/bugs/<slug-do-bug>-REVIEW.md`

O arquivo registra a avaliação mais recente e preserva o histórico das
anteriores.

## Vereditos e encaminhamento

| Veredito | Condição |
|----------|----------|
| `Aprovado` | Requisitos e verificações atendidos, sem bloqueadores ou achados altos |
| `Aprovado com ressalvas` | Sem bloqueadores; achados restantes com risco e aceite explícito |
| `Reprovado` | Requisito faltante, verificação falhando, bloqueador ou achado alto sem tratamento |

Resultado reprovado volta para a etapa de origem: requisito → `create-prd`;
arquitetura → `create-technical-design`; plano → `create-implementation-plan`;
defeito → `implement`; bug → `fix-bug`.

## Posição no fluxo SDD

```text
create-prd → (create-technical-design, opcional) → create-implementation-plan → implement → review
fix-bug → review
```

O Gate 5 (conclusão do trabalho) exige veredito `Aprovado` ou `Aprovado com
ressalvas` aceitas.
