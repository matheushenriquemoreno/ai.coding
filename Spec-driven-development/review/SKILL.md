---
name: review
description: >
  Avalia de forma independente se a implementação atende ao PRD, ao design
  técnico, ao plano e aos critérios de aceitação — com evidência objetiva por
  requisito, achados classificados por severidade, veredito e encaminhamento.
  É o gate final obrigatório do fluxo. Use SEMPRE que o usuário pedir review,
  revisar ou validar uma implementação, conferir se a entrega atende à
  especificação, ou ao concluir o escopo planejado de uma feature — inclusive
  o review obrigatório ao fim de cada fase implementada, antes de qualquer
  fase seguinte, e a validação de correções do fluxo fix-bug. O revisor não
  corrige código: registra achados e encaminha para a etapa responsável. Não
  use para escrever código (implement), requisitos (create-prd), arquitetura
  (create-technical-design) ou planejamento (create-implementation-plan).
---

# Review

## Objetivo

Avaliar de forma independente se a implementação atende aos requisitos,
respeita as decisões técnicas, cobre os critérios de aceitação e mantém a
qualidade esperada do projeto.

O review não é apenas uma verificação de compilação ou de testes: é o **gate
final de conformidade** entre especificação, plano e resultado entregue (Gate 5
do fluxo). Sem veredito `Aprovado` ou `Aprovado com ressalvas` aceitas, o
trabalho não está concluído.

## Quando usar e roteamento

Use ao fim de cada fase implementada (review obrigatório antes de qualquer
fase seguinte), ao concluir o escopo planejado (review final) e no fluxo de
bugs, para validar correções.

| Achado apontar para | Encaminhe para |
|---------------------|----------------|
| Requisito incompleto ou contraditório | `create-prd` |
| Decisão ou arquitetura inadequada | `create-technical-design` |
| Ordem ou detalhamento insuficiente | `create-implementation-plan` |
| Defeito na solução implementada | `implement` |
| Comportamento inesperado que caracteriza bug | `fix-bug` |

Um resultado reprovado volta para a etapa que originou o problema — nunca é
resolvido com alterações silenciosas durante a própria revisão. Ao encaminhar
para `create-prd`, o achado deve deixar explícito o que está incompleto ou
contraditório — quais requisitos e qual evidência — para que a revisão do PRD
seja cirúrgica, não um recomeço do zero.

## Entradas

**Fluxo principal:**

- PRD aprovado; design técnico aprovado, quando existir; plano e fases
  aprovados.
- Estado da implementação (`fases/IMPLEMENTATION-STATE.md`).
- Alterações realizadas e evidências produzidas.
- Convenções e critérios de qualidade do projeto.

**Fluxo de bugs (`fix-bug` → `review`):** o relatório do bug, a reprodução
original, o teste de regressão, a proposta de correção e as evidências da
correção substituem o PRD, o design e o plano que não forem aplicáveis ao
defeito.

## Independência da revisão

Sempre que possível, delegue o review a um subagente **que não participou da
implementação**. Quem escreveu o código reaplica o modelo mental que pode ter
produzido o gap; o revisor independente rederiva as conclusões a partir dos
artefatos.

**Informe ao revisor:** objetivo específico; escopo declarado; artefatos a
analisar; resultado esperado; evidências que devem sustentar cada conclusão;
limitações e perguntas em aberto.

Regras do revisor:

- Trabalhe com contexto independente e produza **evidência objetiva** para
  cada requisito e critério de aceitação.
- **Requisito sem evidência é requisito não comprovado** — presunção não conta.
- **Não corrija o código nem altere artefatos durante a avaliação.** Registre
  os achados e encaminhe.
- No fluxo de bugs, valide adicionalmente: a reprodução original, o teste de
  regressão e a evidência de que a causa confirmada deixou de ocorrer.

O retorno é uma síntese objetiva — conclusões, evidências e pontos incertos —,
não a transferência integral do conteúdo analisado.

Sem suporte a subagentes, execute a revisão você mesmo — mas rederive as
conclusões a partir dos artefatos e das evidências, não da memória da
implementação.

## Fluxo de trabalho

### Passo 1 — Preparar a revisão

1. Confirme o **escopo declarado como implementado** no
   `fases/IMPLEMENTATION-STATE.md`: fases concluídas, tarefas, evidências,
   desvios e bloqueios registrados.
2. Leia os artefatos de origem (PRD, design, plano e fases) e o resultado real
   da implementação (código e testes).
3. Identifique as convenções e critérios de qualidade do projeto que a
   implementação deveria respeitar.

### Passo 2 — Executar as verificações obrigatórias

Cada verificação produz um resultado com evidência — não uma impressão:

| Verificação | Pergunta principal |
|-------------|--------------------|
| Requisitos | Todos os requisitos obrigatórios foram implementados? |
| Critérios de aceitação | Cada comportamento esperado possui evidência? |
| Testes | Os testes existem, verificam o comportamento correto e estão passando? |
| Design técnico | A implementação respeita a arquitetura e as decisões registradas? |
| Plano | As tarefas foram executadas na abrangência planejada? |
| Escopo | Existe alguma alteração não autorizada ou funcionalidade extra? |
| Qualidade | O código segue os padrões, convenções e limites de complexidade do projeto? |
| Padrões do projeto | As regras, convenções e abstrações existentes foram respeitadas? |
| Manutenibilidade | A implementação evita duplicação, responsabilidades misturadas e abstrações desnecessárias? |
| Riscos | Impactos de segurança, dados, desempenho e operação foram avaliados quando relevantes? |

Construa a **matriz de rastreabilidade**: cada requisito do PRD → onde está
no código → teste correspondente → evidência da verificação. Requisito
Desejável deliberadamente não entregue precisa constar na matriz como adiado
aceito, não como ausência. Inclua casos de erro e borda. Execute (ou analise
criticamente) as verificações automatizadas e manuais previstas no plano,
usando os comandos que o projeto já adota.

Avalie também, quando aplicável ao escopo, os impactos transversais:
segurança, privacidade, dados, desempenho, compatibilidade, observabilidade e
migração — com o resultado registrado na verificação "Riscos" ou nos achados.

### Passo 3 — Classificar os achados

Cada problema encontrado recebe: descrição, **severidade**, evidência, impacto,
recomendação e encaminhamento.

| Severidade | Significado |
|------------|-------------|
| Bloqueador | Impede a entrega ou viola requisito essencial, segurança ou integridade de dados |
| Alto | Causa falha relevante, risco elevado ou ausência de cobertura obrigatória |
| Médio | Problema importante, mas que não bloqueia a entrega se houver aceite explícito |
| Baixo | Melhoria ou problema de baixo impacto |
| Informativo | Observação sem necessidade imediata de correção |

### Passo 4 — Emitir o veredito

- **`Aprovado`** — requisitos e verificações obrigatórias atendidos, sem
  achados bloqueadores ou altos.
- **`Aprovado com ressalvas`** — sem bloqueadores, e os achados restantes
  documentados com risco e **aceite explícito** do solicitante (registre quem
  aceitou e o risco aceito).
- **`Reprovado`** — requisito faltante, verificação obrigatória falhando,
  achado bloqueador ou achado alto sem tratamento.

O veredito acompanha a **próxima ação**, condicionada ao escopo revisado:

- Escopo completo aprovado → **trabalho concluído** (Gate 5).
- Fase aprovada → **retornar ao `implement`** para a próxima fase pendente.
- Correção de bug aprovada → **bug fechado**.
- Reprovado em qualquer escopo → encaminhamento pela tabela de roteamento.

### Passo 5 — Escrever o REVIEW.md

- Fluxo principal: `.specs/<slug-da-feature>/REVIEW.md`.
- Fluxo de bugs: `.specs/bugs/<slug-do-bug>-REVIEW.md` — mesma estrutura,
  com a matriz adaptada às validações do bug (reprodução, causa, regressão).

O arquivo registra a **avaliação mais recente** e **preserva o histórico das
anteriores**: a cada nova avaliação, incremente a versão e mova o veredito
anterior para o histórico. O status do documento segue o ciclo `Não iniciado` →
`Em revisão` → veredito.

## Template do REVIEW.md

```markdown
# Review — [Nome da feature ou bug]

| Status       | Em revisão  |
|--------------|-------------|
| Created      | YYYY-MM-DD  |
| Last Updated | YYYY-MM-DD  |

**Escopo revisado:** [implementação completa | fase NN | correção do bug <slug>]
**Versão da avaliação:** [1, 2, ... — incrementa a cada nova avaliação]

## Artefatos analisados

- PRD: [caminho] | Design técnico: [caminho ou "dispensado"]
- Plano e fases: [caminhos]
- Estado da implementação: [caminho]
- Convenções e critérios do projeto: [o que foi consultado]

## Resumo executivo

[2 a 5 frases: o que foi revisado, veredito alcançado e os pontos principais.]

## Resultado das verificações obrigatórias

| Verificação | Resultado | Evidência |
|-------------|-----------|-----------|
| [as 10 verificações] | Atendida / Achado [ID] / Não verificado | [onde consta] |

## Matriz de rastreabilidade

| Requisito | Código | Teste | Evidência | Status |
|-----------|--------|-------|-----------|--------|
| [ID do PRD] | [arquivo/componente] | [arquivo/caso] | [comando e resultado] | Comprovado / Não comprovado |

Requisito sem evidência é não comprovado.

## Achados

| ID | Severidade | Achado | Evidência | Impacto | Recomendação | Encaminhamento |
|----|-----------|--------|-----------|---------|--------------|----------------|
| A-01 | [severidade] | [descrição] | [onde consta] | [efeito] | [o que fazer] | [skill] |

## Riscos residuais e ressalvas aceitas

- [Risco ou ressalva — risco envolvido — aceite explícito de quem]

## Veredito

**Veredito:** [Aprovado / Aprovado com ressalvas / Reprovado]
**Fundamentação:** [por que este veredito]

## Próxima ação

[Encaminhamento por achado — ou "trabalho concluído".]

## Histórico de revisões anteriores

| Versão | Data | Veredito | Resumo |
|--------|------|----------|--------|
| 1 | YYYY-MM-DD | [veredito] | [motivo em uma linha] |
```

## Regras de qualidade

- [ ] Todo requisito do PRD tem evidência objetiva na matriz — ou está registrado como não comprovado / adiado aceito
- [ ] Casos de erro e borda dos critérios de aceitação foram verificados, não só o caminho feliz
- [ ] As verificações automatizadas previstas no plano foram executadas ou analisadas com resultado registrado
- [ ] Alterações fora do escopo e funcionalidades extras foram investigadas
- [ ] Cada achado tem severidade, evidência, impacto, recomendação e encaminhamento
- [ ] Ressalvas aceitas registram o risco e o aceite explícito do solicitante
- [ ] Nenhum código ou artefato foi alterado durante a revisão
- [ ] O veredito só é `Aprovado`/`Aprovado com ressalvas` sem bloqueadores e sem achados altos sem tratamento (Gate 5)
- [ ] O histórico de revisões anteriores foi preservado
- [ ] No fluxo de bugs: reprodução original, teste de regressão e eliminação da causa foram validados

## Erros comuns

**Review de compilação**
Errado: rodar build e testes, tudo verde, aprovado.
Certo: o gate é de conformidade com especificação — requisito por requisito,
com evidência. Verde sem rastreabilidade não prova entrega.

**Corrigir durante a revisão**
Errado: encontrar o defeito e arrumar o código "já que é rápido".
Certo: registrar, classificar e encaminhar. Revisor que corrige deixa de ser
independente e o histórico perde a fronteira entre implementar e validar.

**Evidência presumida**
Errado: "o requisito CHECK-03 deve estar ok porque o teste passa".
Certo: localizar código e teste correspondentes, verificar o que o teste
afirma de fato e registrar a evidência. Requisito sem evidência não comprovado.

**Achado sem rota**
Errado: lista de problemas sem encaminhamento, esperando que alguém descubra
o que fazer.
Certo: cada achado aponta a etapa responsável pela correção.

**Severidade como opinião**
Errado: classificar por sensação, sem impacto descrito.
Certo: severidade decorre do impacto e da evidência — e define o veredito:
bloqueador ou alto sem tratamento reprova.

**Histórico descartado**
Errado: sobrescrever o REVIEW.md e perder as avaliações anteriores.
Certo: avaliação mais recente no corpo, anteriores no histórico — o rastro das
reprovações é parte da evidência de que o gate funcionou.
