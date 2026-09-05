---
name: create-technical-design
description: >
  Define a solução técnica de uma feature com PRD aprovado: arquitetura,
  componentes e responsabilidades, tecnologias com motivo, fluxo de dados,
  contratos, modelo de dados, decisões com trade-offs e matriz de
  rastreabilidade com os requisitos. Use SEMPRE que o usuário pedir design
  técnico, documento de arquitetura, desenho da solução, especificação
  técnica ou decidir "como implementar" o que um PRD descreve — e também
  quando a mudança envolver integrações, migrações, alto risco, múltiplos
  componentes ou decisões arquiteturais, mesmo sem pedido explícito. Exige um
  PRODUCT-REQUIREMENTS.md em status Aprovado; sem isso, redirecione para
  create-prd. Não use para requisitos de produto (create-prd), para planejar
  fases e tarefas (create-implementation-plan) ou para escrever código
  (implement).
---

# Criar Design Técnico

## Objetivo

Definir uma solução técnica coerente com o PRD, reunindo as tecnologias,
componentes, contratos, dados e decisões necessárias para atender aos
requisitos.

Esta skill é opcional no fluxo. Ela vale a pena quando o usuário pedir um
design ou quando a mudança tiver complexidade, risco, integrações, migrações
ou decisões arquiteturais que justifiquem um artefato separado. Em mudanças
pequenas, o plano de implementação pode registrar as premissas técnicas
mínimas e seguir sem este documento.

O design técnico é a fonte de verdade para arquitetura e decisões técnicas.
Ele responde **como a solução será estruturada e quais escolhas técnicas a
suportam** — nunca cria requisitos de produto, que pertencem ao PRD.

## Quando usar e roteamento

Use quando houver um PRD aprovado e a solução precisar ser desenhada.

| Situação | Encaminhe para |
|----------|----------------|
| Não existe PRD para a iniciativa | `create-prd` |
| PRD existe, mas está em `Rascunho` ou `Em revisão` | `create-prd` — artefato não aprovado não é especificação; o design não começa sobre base móvel |
| Falta um requisito de produto para o design fechar | `create-prd` — atualize o PRD antes de continuar |
| Ordenar o trabalho em fases e tarefas | `create-implementation-plan` |
| Comportamento incorreto já implementado | `fix-bug` |

## Entrada obrigatória

Um `.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md` em status `Aprovado`.

O design não repete a entrevista de produto já respondida no PRD. As perguntas
daqui em diante se concentram nas **lacunas técnicas** que impedem uma
implementação segura: abordagem da solução, componentes, contratos, dados,
integrações e riscos técnicos.

Se durante o design surgir um requisito de produto novo ou uma mudança de
escopo, interrompa, atualize o PRD pela skill `create-prd` e só então retome —
decisão técnica sobre escopo desatualizado é trabalho desperdiçado.

## PRD revisado (reentrada)

Quando o PRD for materialmente revisado depois da aprovação — tipicamente após
uma reprovação no `review` — o design existente fica desatualizado nos pontos
ligados aos requisitos que mudaram. Não reescreva o documento: revisite o que
foi afetado.

1. Leia o histórico do PRD e liste os requisitos alterados, novos e removidos.
2. Revisite apenas o que depende deles: matriz de rastreabilidade, decisões
   (`DEC-NN`) influenciadas, componentes, contratos e dados afetados. Decisões
   novas ganham novos `DEC-NN`; decisões revertidas ficam no histórico.
3. Atualize `Last Updated` e o histórico; revalide com o solicitante e
   reaprove o design — o Gate 2 vale novamente.
4. Encaminhe a cascata adiante: o plano de implementação precisa ser
   revisitado antes de a execução continuar.

## Princípio central — Arquitetura, não implementação

Antes de incluir qualquer detalhe, pergunte: **"se trocarmos de biblioteca ou
framework amanhã, isso ainda vale?"**

- **Sim** → decisão arquitetural: inclua.
- **Não** → detalhe de implementação: exclua (pertence ao plano ou ao código).

**Inclua:** contratos de API e eventos, esquemas de dados, componentes e seus
limites, escolhas de tecnologia com motivo, fronteiras de integração,
estratégias de segurança e observabilidade, decisões com alternativas e
trade-offs.

**Exclua:** comandos de terminal, trechos de código, sintaxe específica de
framework, caminhos de arquivo, configuração de ferramenta.

O design deve sobreviver a mudanças de implementação: se o time trocar a
biblioteca de persistência ou reescrever um serviço, o documento continua
válido. Versões, configurações e detalhes de código só entram quando forem,
eles mesmos, uma decisão arquitetural necessária.

## Fluxo de trabalho

### Passo 1 — Ler o PRD e o projeto

Antes de qualquer pergunta ao usuário:

1. Leia o PRD e separe: requisitos (com IDs e prioridades), restrições,
   critérios de aceitação e perguntas em aberto que afetem a técnica.
2. Investigue a arquitetura existente no código e na documentação:
   - Quais partes serão **reutilizadas**, quais serão **alteradas** e quais
     serão **criadas**.
   - Padrões consolidados, abstrações reutilizáveis e fronteiras de integração.
   - Dívida técnica e limitações conhecidas que a solução precisa respeitar.

Princípio: se a resposta está no projeto, leia antes de perguntar. Registre
achados como observações, não conclusões.

### Passo 2 — Delegação de investigação técnica (opcional)

Quando houver grande volume de código, vários repositórios, documentação
técnica extensa ou múltiplas alternativas a comparar, delegue a investigação a
um subagente — sempre que houver suporte e a tarefa puder ser delimitada com
clareza.

**Informe ao subagente:** objetivo específico; escopo da investigação;
repositórios, artefatos ou fontes a analisar; resultado esperado; evidências a
apresentar; limitações e perguntas que devem permanecer em aberto.

**Espere de volta uma síntese objetiva contendo:** arquitetura existente
relevante; comparação de alternativas com prós e contras; dependências
identificadas; riscos mapeados; fontes consultadas; pontos incertos. O
subagente deve **separar fatos observados de recomendações**.

Limites da delegação:

- A investigação é somente leitura: o subagente não altera artefatos nem código.
- A delegação não produz decisão arquitetural sozinha: o agente principal
  valida os achados e escolhe a abordagem.
- A síntese substitui o conteúdo bruto.
- Sem suporte a subagentes, execute a investigação de forma sequencial.

### Passo 3 — Entrevista técnica

Não redija nada antes de fechar as lacunas técnicas. Não repita perguntas que
o PRD já respondeu (problema, usuários, escopo, prioridades) — concentre-se no
que falta para implementar com segurança.

**Disciplina de entrevista:**

1. **Um assunto por vez.** Uma pergunta focada por vez; subtópicos intimamente
   relacionados podem ir juntos, assuntos diferentes nunca.
2. **Siga os ramos.** Resposta que revela novo trade-off, alternativa,
   restrição ou fronteira de integração: resolva esse ramo antes de voltar.
3. **Ofereça uma resposta recomendada** quando fizer sentido, derivada do que
   foi observado no projeto — o usuário aceita rápido ou corrige, e os dois
   caminhos avançam.
4. **Projeto primeiro.** Pergunta que o passo 1 ou 2 responde não é pergunta.
5. **Registre, não invente.** Decisão não tomada vira pergunta em aberto;
   lacuna técnica que não bloqueia vira premissa com risco explícito.

**O que a entrevista técnica precisa cobrir:**

1. A abordagem da solução em alto nível e por que ela, e não uma alternativa.
2. Decisões técnicas já tomadas e o raciocínio por trás de cada uma.
3. Componentes, responsabilidades e limites que precisam ser definidos.
4. Fluxo de dados, contratos, persistência, integrações e eventos aplicáveis.
5. Requisitos transversais pertinentes: segurança, privacidade, desempenho,
   observabilidade, resiliência e migração.
6. Alternativas relevantes a comparar e os trade-offs de cada uma.
7. Riscos técnicos da abordagem e dependências externas.

**Checagem interna antes de redigir.** Responda sem inventar nada; se qualquer
resposta exigir invenção, a entrevista não terminou:

- Qual é a abordagem da solução e quais alternativas foram consideradas?
- O que será reutilizado, alterado e criado na arquitetura existente?
- Cada requisito do PRD tem uma estratégia técnica correspondente?
- Cada tecnologia escolhida tem responsabilidade e motivo registrados?
- Quais são os riscos, as dependências e as migrações envolvidas?

### Passo 4 — Redação do design

Salve o documento em `.specs/<slug-da-feature>/TECHNICAL-DESIGN.md` — a mesma
pasta do PRD da iniciativa. Registre o status inicial como `Rascunho`.

- Preencha todas as seções do template.
- Seções marcadas como "quando aplicável" entram preenchidas ou com
  "Não aplicável — [motivo breve]". Seção omitida é ambiguidade: o leitor não
  sabe se foi esquecida ou deliberadamente excluída.
- Dê a cada decisão um identificador (`DEC-01`, `DEC-02`, ...): o plano de
  implementação referenciará essas decisões nas tarefas, mantendo a cadeia de
  rastreabilidade requisito → decisão → tarefa.
- Inclua um diagrama da arquitetura quando ele reduzir ambiguidade, em texto
  estruturado ou na notação de diagrama que o projeto já usa.

### Passo 5 — Revisão com o solicitante

Atualize o status para `Em revisão` e apresente o rascunho. Pergunte:

- A abordagem escolhida é a que o solicitante tinha em mente?
- Há decisões, alternativas ou riscos faltando?
- Alguma seção "Não aplicável" merecia ser preenchida?

Se o feedback revelar lacuna, contradição ou requisito de produto novo, volte
ao passo 3 (ou redirecione para `create-prd` no caso de escopo) e repita.

Marque `Aprovado` somente quando arquitetura, tecnologias, riscos e
rastreabilidade estiverem definidos (Gate 2 do fluxo). Enquanto uma decisão que
impede implementação segura estiver em aberto, o design permanece em
`Rascunho` ou `Em revisão`. Quando uma versão nova substituir a atual, marque a
antiga como `Obsoleto`.

### Passo 6 — Encaminhamento

Ao concluir, informe o caminho do artefato e a próxima etapa:

```text
Design técnico criado em .specs/<slug-da-feature>/TECHNICAL-DESIGN.md

Próxima etapa:
- create-implementation-plan — transforma PRD + design em fases e tarefas
  executáveis (exige este design aprovado)
```

## O que significa reunir as tecnologias

O design técnico não é um inventário de tecnologias. Uma lista de nomes não
implementa nada e não sobrevive à primeira dúvida do time. Para cada
tecnologia ou mecanismo relevante, registre:

- **Qual responsabilidade atende** — o problema técnico que ela resolve na
  solução.
- **Se já existe no projeto ou será introduzida** — introduzir tecnologia tem
  custo de aprendizado, operação e manutenção; reusar tem custo de adequação.
- **Qual requisito ou restrição do PRD influencia a escolha** — escolha sem
  requisito que a justifique é preferência, não decisão.
- **Quais dependências ou riscos cria** — o que a solução passa a exigir para
  funcionar e o que pode quebrar.
- **Quais alternativas foram consideradas**, quando houver — e por que perderam.

Versões, configurações e detalhes de código só entram quando forem eles mesmos
a decisão arquitetural. O resto pertence ao plano ou à implementação.

## Template do design técnico

```markdown
# Design Técnico — [Nome da feature ou produto]

| Status       | Rascunho    |
|--------------|-------------|
| Created      | YYYY-MM-DD  |
| Last Updated | YYYY-MM-DD  |

PRD de referência: `.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md` (Aprovado)

## Histórico de atualizações

| Data       | Alteração      |
|------------|----------------|
| YYYY-MM-DD | Versão inicial |

## Contexto técnico e estado atual

Como o sistema é hoje: arquitetura relevante, padrões consolidados,
integrações existentes e limitações conhecidas que cercam esta mudança.

## Objetivos técnicos e limites da solução

O que a solução técnica precisa alcançar para atender ao PRD e até onde ela
vai. Derive dos requisitos — não crie objetivos de produto novos.

## Escopo técnico, exclusões e evoluções futuras

### Dentro do escopo técnico
- [parte do sistema que esta mudança toca]

### Exclusões
- [o que a solução deliberadamente não cobre] — [motivo]

### Evoluções futuras
- [para onde a arquitetura pode crescer sem retrabalho estrutural]

## Arquitetura e componentes

Visão geral da solução e de seus componentes.

- **[Componente A]** — responsabilidade, limites e o que não é responsabilidade dele.
- **[Componente B]** — idem.

Comunicação entre componentes: quem chama quem, de forma síncrona ou
assíncrona, e quais fronteiras existem.

[Diagrama quando reduzir ambiguidade.]

## Tecnologias e responsabilidades

| Tecnologia ou mecanismo | Responsabilidade que atende | Já existe ou será introduzida | Requisito ou restrição que influencia | Dependências ou riscos que cria |
|------------------------|----------------------------|------------------------------|---------------------------------------|---------------------------------|
| [tecnologia] | [qual problema técnico resolve] | [existente / nova] | [ID do requisito ou restrição] | [o que passa a ser exigido ou pode quebrar] |

Alternativas consideradas: [quais e por que perderam — ou "nenhuma alternativa
relevante"].

## Fluxo de dados e integrações

1. [Passo] — [origem] → [destino] ([método/protocolo, síncrono ou assíncrono])
2. [Passo] — idem.

Integrações externas: sistemas, fronteiras, o que cada lado espera e o que
acontece quando o outro lado falha.

## Contratos de API, eventos ou interfaces (quando aplicável)

| Contrato | Consumidor | Forma | Esquema resumido |
|----------|-----------|-------|------------------|
| [endpoint/evento/interface] | [quem usa] | [REST, evento, função...] | [campos e tipos essenciais] |

## Modelo e alterações de dados (quando aplicável)

**Novas entidades/tabelas/coleções:** [nome] — campos essenciais, índices e
motivo de cada índice.

**Alterações em dados existentes:** [mudança, restrições e o que precisa
migrar].

## Segurança, privacidade e observabilidade (quando aplicável)

- **Segurança:** autenticação e autorização envolvidas, dados sensíveis e como
  são tratados, validação de fronteiras externas.
- **Privacidade:** dados pessoais tocados, retenção e conformidade aplicável.
- **Observabilidade:** o que precisa ser medido, logged e alertado para a
  solução ser operável — e o que nunca deve ser registrado (segredos, dados
  sensíveis).

## Desempenho, disponibilidade e resiliência (quando aplicável)

- **Desempenho:** alvos de latência ou throughput quando o PRD estabelecer
  expectativa.
- **Disponibilidade:** requisitos de disponibilidade e o que depende de
  terceiros.
- **Resiliência:** comportamento esperado em falha de dependência, novas
  tentativas, degradação e idempotência.

## Decisões, alternativas e trade-offs

| ID | Decisão | Alternativas consideradas | Motivo da escolha | Trade-offs aceitos |
|----|---------|---------------------------|-------------------|--------------------|
| DEC-01 | [o que foi decidido] | [opções avaliadas] | [por que esta] | [o que se abriu mão] |

## Riscos, dependências e migração (quando aplicável)

| Risco | Impacto | Probabilidade | Mitigação |
|-------|---------|---------------|-----------|
| [descrição] | Alto / Médio / Baixo | Alta / Média / Baixa | [estratégia] |

Dependências externas: [o que precisa existir ou acontecer fora da equipe].

Migração: [o que precisa ser migrado, ordem e forma de reversão].

## Matriz de rastreabilidade com o PRD

Todo requisito do PRD deve aparecer aqui com a parte do design que o atende.
Célula vazia é requisito sem estratégia técnica — o design não está pronto.
Requisito Desejável deliberadamente sem cobertura nesta versão deve constar
marcado como adiado, nunca simplesmente ausente.

| Requisito do PRD | Onde o design atende | Observações |
|------------------|----------------------|-------------|
| [ID do requisito] | [componente, decisão ou seção] | [se houver] |

## Perguntas em aberto

| Pergunta | Por que importa | Status |
|----------|-----------------|--------|
| [pergunta] | [impacto se permanecer sem resposta] | Aberta / Resolvida |
```

## Regras de qualidade

**Verificação de rastreabilidade:**

- [ ] Todo requisito do PRD aparece na matriz com a parte do design que o atende — Desejável adiado está marcado explicitamente
- [ ] Cada tecnologia listada tem responsabilidade, requisito que a influencia e dependências/risco registrados
- [ ] Cada decisão tem identificador (`DEC-NN`), alternativas e trade-offs

**Verificação de escopo:**

- [ ] Nenhum requisito de produto novo foi criado (se surgiu, volte ao `create-prd`)
- [ ] Nenhuma decisão importante está escondida em detalhe de implementação
- [ ] Seções "quando aplicável" estão preenchidas ou marcadas "Não aplicável" com motivo

**Verificação do documento:**

- [ ] O conteúdo sobrevive a uma troca de biblioteca ou framework (detalhes de execução ficaram de fora)
- [ ] Riscos e dependências têm impacto, probabilidade e mitigação
- [ ] O design só recebe status `Aprovado` com arquitetura, tecnologias, riscos e rastreabilidade definidos (Gate 2)

## Erros comuns

**Inventário de tecnologias sem responsabilidade**
Errado: uma lista "usaremos X, Y e Z" sem explicar o que cada uma resolve.
Certo: cada tecnologia com a responsabilidade que atende, o requisito que a
justifica e o risco que cria. Lista sem motivo não é decisão — é chute com
nomes.

**Decisão escondida em detalhe de implementação**
Errado: a escolha por eventos em vez de chamada direta aparece só dentro de um
exemplo de código.
Certo: a escolha é uma `DEC-NN` com alternativas e trade-offs; o código é
consequência, não a decisão.

**Criar requisito de produto no design**
Errado: "o sistema também deverá exportar relatórios" surgindo pela primeira
vez no design.
Certo: interromper, voltar ao `create-prd`, atualizar o PRD e retomar. Requisito
que nasce no design não tem crítica, prioridade nem critério de aceitação.

**Repetir a entrevista do PRD**
Errado: reabrir problema, usuários e prioridades já respondidos no PRD
aprovado.
Certo: perguntar apenas o que é lacuna técnica. Reentrevistar produto desperdiça
a atenção do usuário e reabre decisões fechadas.

**Detalhe de execução disfarçado de arquitetura**
Errado: versão exata de biblioteca, comando de build ou caminho de arquivo no
corpo do design.
Certo: só quando o detalhe for ele mesmo a decisão arquitetural; o resto vai
para o plano ou para a implementação.

**Requisito sem estratégia técnica**
Errado: matriz de rastreabilidade com células vazias tratadas como "ok".
Certo: célula vazia significa que o design não está pronto — ou o requisito
precisa de decisão, ou precisa voltar ao PRD.
