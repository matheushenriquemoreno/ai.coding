# fix-bug

Investiga e corrige um comportamento incorreto sem tratar suposição como causa
confirmada. A skill registra esperado vs. observado, cria reprodução
determinística, testa hipóteses uma variável por vez, confirma a causa raiz
com evidência observável, aplica a menor correção necessária e valida com
teste de regressão que falha antes e passa depois.

Fluxo de bugs: `fix-bug` → `review`. A correção é aplicada pela própria skill
— sem passar pelo `implement`, que só executa planos de feature.

## Quando usar

Diante de bug, defeito, erro, falha ou comportamento inesperado — em qualquer
etapa do fluxo, relatado pelo usuário ou encaminhado pelo `review`.

Se a investigação revelar que o problema é outra coisa, o fluxo é
interrompido e redirecionado: nova necessidade ou mudança de escopo →
`create-prd`; decisão arquitetural → `create-technical-design`; trabalho já
planejado → `implement`.

## Artefatos produzidos

```text
.specs/bugs/
├── <slug-do-bug>.md            # relatório do bug (esperado, reprodução, hipóteses, causa, correção, validações)
└── <slug-do-bug>-REVIEW.md     # gerado pelo review, validando a correção
```

Além do relatório: código corrigido e teste de regressão.

## Ciclo de status do bug

```text
Em investigação → Confirmado → Em correção → Resolvido
                      ↘ Bloqueado (causa raiz não confirmada — o comportamento não é alterado)
```

## Posição no fluxo SDD

```text
fix-bug → review
```

O bug só é considerado fechado após o `review` validar a reprodução original,
o teste de regressão e a evidência de que a causa confirmada deixou de ocorrer.
