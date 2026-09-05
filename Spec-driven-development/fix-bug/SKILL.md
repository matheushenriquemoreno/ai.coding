---
name: fix-bug
description: >
  Investiga e corrige um comportamento incorreto sem tratar suposição como
  causa confirmada: registra esperado vs. observado, cria reprodução
  determinística, testa hipóteses uma variável por vez, confirma a causa raiz
  com evidência observável, aplica a menor correção necessária e valida com
  teste de regressão que falha antes e passa depois — encaminhando o resultado
  ao review. Use SEMPRE que o usuário relatar bug, defeito, erro, falha,
  comportamento inesperado ou incorreto, algo quebrado ou que "não funciona
  como deveria", em qualquer etapa do fluxo. Não use quando a investigação
  revelar que o problema é, na verdade, nova funcionalidade ou mudança de
  escopo (redirecione para create-prd) ou decisão arquitetural
  (create-technical-design) — e não use para implementar o que já está
  planejado em fases (implement).
---

# Corrigir Bug

## Objetivo

Investigar e corrigir um comportamento incorreto **sem tratar uma suposição
como causa confirmada**. A skill combina o diagnóstico do problema com a
aplicação da correção e prepara a validação posterior pelo `review`.

Fluxo de bugs: `fix-bug` → `review`. A correção é aplicada aqui — ela não
passa pela skill `implement`, que só executa planos de feature.

## Quando usar e roteamento

Use diante de comportamento incorreto em qualquer etapa do fluxo — relatado
pelo usuário ou encaminhado pelo `review`.

Se a investigação mostrar que o problema é outra coisa, interrompa e
redirecione:

| O que a investigação revelou | Encaminhe para |
|------------------------------|----------------|
| Nova necessidade ou mudança de escopo | `create-prd` |
| Decisão arquitetural ou de design técnico | `create-technical-design` |
| Trabalho já planejado em fases de uma feature | `implement` |

## Fluxo de trabalho

### Passo 1 — Registrar o bug

Crie `.specs/bugs/<slug-do-bug>.md` (slug curto, minúsculas com hífens, ex.:
`checkout-valortotal-negativo.md`) e registre:

1. **Comportamento esperado** — o que deveria acontecer.
2. **Comportamento observado** — o que acontece de fato.
3. **Contexto e evidências** — entradas, ambiente, frequência (sempre /
   intermitente / sob condição), logs e saídas disponíveis.

Status inicial: `Em investigação`.

### Passo 2 — Reproduzir

1. Crie uma **reprodução determinística** — passos que levem ao sintoma de
   forma confiável. Se não for possível, registre por quê e o que a substitui
   (evidências indiretas, frequência observada, condições de ocorrência).
2. Confirme que a reprodução apresenta **exatamente o sintoma relatado** — não
   um sintoma parecido. Reprodução que prova outra coisa valida a correção
   errada.
3. Atualize o status para **`Confirmado`** quando a reprodução ou as evidências
   comprovarem o sintoma relatado.

### Passo 3 — Investigar a causa

1. Formule **hipóteses testáveis** e ordene por probabilidade.
2. Teste uma hipótese por vez, **alterando uma variável por vez** — teste que
   muda várias coisas ao mesmo tempo não informa nada.
3. Registre cada hipótese e seu resultado (confirmada ou refutada).
4. Confirme a **causa raiz com evidência observável** — o mecanismo que produz
   o sintoma, não o lugar mais conveniente para mexer.
5. Se a causa não puder ser confirmada: registre o bug como **`Bloqueado`**,
   documente o que foi tentado e o que falta — e **não altere o comportamento
   da aplicação**. Correção sobre causa não confirmada é chute com verniz de
   solução.

### Passo 4 — Propor a correção e o teste de regressão

1. Registre uma **proposta de correção concreta**: onde mudar, o que muda e
   por que isso elimina a causa confirmada.
2. Registre o **teste de regressão**: o teste que falha na presença do defeito
   e passa na sua ausência.
3. Crie ou execute o teste de regressão **antes da correção** e confirme que
   ele **falha pelo motivo certo** — teste de regressão que nunca viu o defeito
   não prova que a correção funciona.
4. Atualize o status para **`Em correção`** ao iniciar a aplicação.

### Passo 5 — Corrigir e validar

1. Aplique a **menor correção necessária**. Refatoração, limpeza e melhorias
   "aproveitadas" ficam de fora — a correção precisa ser pequena para ser
   auditável.
2. Execute as validações, registrando evidências:
   - Teste de regressão: agora **passa**.
   - Reprodução original: **não reproduz mais** o sintoma.
   - Testes relevantes do projeto: sem regressão.
3. Atualize o relatório: validações, riscos remanescentes e prevenções
   futuras; status **`Resolvido`** — somente depois de a correção validada.
4. Siga os padrões e verificações do projeto identificados para o código
   tocado.

Quando o projeto usar controle de versão, feche com um commit atômico:
correção + teste de regressão + relatório do bug atualizados juntos.

### Passo 6 — Encaminhar para review

O bug só é considerado fechado após o `review` validar a correção (saída:
`.specs/bugs/<slug-do-bug>-REVIEW.md`). Informe:

```text
Bug resolvido: .specs/bugs/<slug-do-bug>.md
Próxima etapa:
- review — valida a reprodução original, o teste de regressão e a evidência
  de que a causa confirmada deixou de ocorrer
```

## Delegação da investigação

Tentativas de reprodução, análise de evidências e verificação de hipóteses
podem ser delegadas a um subagente quando forem independentes e tiverem um
resultado claramente definido — investigação com muitas variáveis consome
contexto que o diagnóstico precisa.

**Informe ao subagente:** objetivo; escopo da investigação; evidências e
arquivos envolvidos; resultado esperado; evidências a apresentar; limitações
e perguntas em aberto.

**Espere de volta:** o caminho analisado, as evidências encontradas, as
hipóteses confirmadas ou refutadas e os pontos ainda incertos. A síntese
substitui a transferência integral do conteúdo da investigação.

A confirmação da causa raiz e a decisão sobre a correção continuam sob
responsabilidade do agente principal. Sem suporte a subagentes, execute de
forma sequencial.

## Regras de qualidade

- [ ] Comportamento esperado e observado registrados com evidências
- [ ] Reprodução determinística — ou registro do porquê não foi possível
- [ ] A reprodução apresenta exatamente o sintoma relatado
- [ ] Hipóteses testadas uma por vez, com uma variável por vez
- [ ] Causa raiz confirmada com evidência observável (ou bug `Bloqueado`, sem alterar comportamento)
- [ ] Proposta de correção ataca a causa, não o sintoma
- [ ] Teste de regressão falhou antes, pelo motivo certo, e passa depois
- [ ] Reprodução original não reproduz mais o sintoma
- [ ] Menor correção necessária — sem melhorias aproveitadas
- [ ] Testes relevantes do projeto executados, sem regressão
- [ ] Status `Resolvido` somente após a validação
- [ ] Se o problema era demanda/arquitetura: fluxo interrompido e redirecionado

## Erros comuns

**Corrigir sem causa confirmada**
Errado: mexer no lugar mais provável até o sintoma sumir.
Certo: hipótese testada, uma variável por vez, causa raiz com evidência. Sem
causa confirmada, o bug fica `Bloqueado` — comportamento não muda por chute.

**Curar o sintoma, não a causa**
Errado: tratar a exceção ou mascarar o valor inválido onde o erro aparece.
Certo: a correção elimina o mecanismo que produz o defeito — senão ele volta
por outro caminho.

**Teste de regressão que nunca falhou**
Errado: escrever o teste depois da correção, quando ele já passa.
Certo: o teste roda antes e falha pelo motivo certo; depois da correção, passa.
É essa ordem que dá ao teste seu poder de prova.

**Reprodução "parecida"**
Errado: validar com um sintoma semelhante ao relatado.
Certo: a reprodução apresenta exatamente o sintoma relatado — validar outra
coisa aprova a correção errada.

**Bug que é demanda**
Errado: tratar falta de funcionalidade ou mudança de comportamento desejado
como defeito e "corrigir".
Certo: nova necessidade e mudança de escopo vão para o `create-prd`; decisão
arquitetural, para o `create-technical-design`.

**Correção aproveitada**
Errado: "já que estou no arquivo", refatorar e mexer em pontos vizinhos.
Certo: a menor alteração que elimina a causa — auditoria fácil, reversão
barata, zero risco extra.

## Template do relatório de bug

```markdown
# Bug — [título curto do problema]

| Status       | Em investigação |
|--------------|-----------------|
| Created      | YYYY-MM-DD      |
| Last Updated | YYYY-MM-DD      |

## Comportamento esperado e observado

**Esperado:** [o que deveria acontecer]
**Observado:** [o que acontece de fato]

## Contexto e evidências

- **Entradas:** [o que foi fornecido ou executado]
- **Ambiente:** [onde ocorre]
- **Frequência:** [sempre / intermitente / sob condição]
- **Evidências:** [logs, saídas, telas]

## Reprodução

[Passos determinísticos — ou o registro do porquê a reprodução determinística
não foi possível e o que a substitui.]

**Confirmação:** a reprodução apresenta exatamente o sintoma relatado —
[sim/não + evidência].

## Hipóteses testadas e resultados

| # | Hipótese | Teste (uma variável por vez) | Resultado |
|---|----------|------------------------------|-----------|
| H1 | [hipótese] | [como foi testada] | Confirmada / Refutada |

## Causa raiz confirmada

[O mecanismo que produz o sintoma, com a evidência observável que o comprova.]

## Proposta de correção

[Onde mudar, o que muda e por que isso elimina a causa confirmada.]

## Teste de regressão

[O teste que falha na presença do defeito e passa na sua ausência.]

## Validações realizadas

- Teste de regressão antes da correção: [falha pelo motivo certo — evidência]
- Correção aplicada: [arquivos alterados — menor alteração necessária]
- Teste de regressão depois: [passa — evidência]
- Reprodução original: [não reproduz mais — evidência]
- Testes relevantes do projeto: [resultado]

## Riscos e prevenções futuras

- [Risco remanescente — prevenção correspondente]
```

Status do bug: `Em investigação` → `Confirmado` → `Em correção` → `Resolvido`
— ou `Bloqueado`, quando a causa raiz não puder ser confirmada.
