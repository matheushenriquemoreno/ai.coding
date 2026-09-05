---
name: create-prd
description: >
  Transforma uma ideia, necessidade ou solicitação de mudança em um PRD claro,
  completo e verificável, por meio de entrevista iterativa e coleta de contexto
  no projeto. Use SEMPRE que o usuário pedir para criar um PRD, documentar ou
  especificar requisitos, detalhar o que será construído, iniciar um novo
  produto ou projeto, adicionar uma nova funcionalidade ou mudar de forma
  relevante o comportamento de um sistema existente — mesmo que não use a
  palavra "PRD". Também use quando o usuário trouxer uma ideia bruta e pedir
  para refiná-la antes de implementar. Não use para bugs (fluxo fix-bug), para
  decisões de arquitetura (create-technical-design) ou para planejamento da
  execução (create-implementation-plan).
---

# Criar PRD

## Objetivo

Transformar uma ideia, necessidade ou solicitação de mudança em requisitos
claros, completos e verificáveis.

Esta skill atende tanto:

- Novos produtos ou projetos.
- Novas funcionalidades em sistemas existentes.
- Alterações relevantes em funcionalidades existentes.

O PRD é a fonte de verdade para o problema, o escopo e os requisitos. Ele
responde **o que será feito, para quem, por quê e com quais limites** — nunca
**como** a solução será implementada. Essa separação existe para que o design
técnico e o plano de implementação possam trabalhar com liberdade dentro de um
escopo estável: quando o PRD mistura os três, o escopo muda a cada decisão
técnica e a rastreabilidade entre requisito, tarefa, código e teste se perde.

Ao final, o documento deve permitir que uma pessoa que não participou das
conversas saiba exatamente o que será construído e por quê, sem precisar de
perguntas de acompanhamento.

## Quando usar e roteamento

Use quando o trabalho for uma novidade: um novo produto, uma nova
funcionalidade ou uma mudança relevante de comportamento. Não use — e
encaminhe — quando a situação pertencer a outra etapa do fluxo:

| O usuário traz... | Encaminhe para |
|-------------------|----------------|
| Comportamento incorreto, defeito, resultado inesperado | `fix-bug` |
| Como estruturar a solução, arquitetura, tecnologias | `create-technical-design` (exige este PRD aprovado) |
| Ordem de execução, fases e tarefas | `create-implementation-plan` (exige este PRD aprovado) |

Se durante o trabalho ficar claro que o pedido é, na verdade, a correção de um
comportamento que já deveria funcionar, interrompa e redirecione para `fix-bug`
— requisitos de produto não são o lugar para descrever defeitos.

## Entradas

- A descrição inicial do usuário (a ideia bruta).
- O contexto conhecido do produto e do projeto.
- Artefatos existentes relacionados à iniciativa (outros PRDs, designs técnicos, revisões).
- Informações observadas no código ou na documentação do projeto, quando aplicável.

## Fluxo de trabalho

Siga os passos em ordem. Os passos 1 e 2 preparam o terreno, o passo 3 é o
coração da skill e os passos 4 a 6 produzem e fecham o artefato.

### Passo 1 — Coleta de contexto no projeto

Antes de entrevistar o usuário, descubra o que o próprio projeto já responde.
Procure:

- Artefatos anteriores em `.specs/` de iniciativas relacionadas.
- Código no mesmo domínio: módulos, componentes e serviços que já tocam no problema.
- Padrões consolidados e decisões visíveis em código, comentários ou documentação.
- Limitações conhecidas: dívida técnica, restrições operacionais, integrações existentes.

O princípio é: **se a resposta está no projeto, leia antes de perguntar.** A
atenção do usuário é o recurso mais caro desta skill; gaste-a apenas com o que
só ele sabe.

Registre os achados como **observações, não conclusões** — por exemplo, "o
módulo X já valida Y no formato Z", e não "devemos reusar o módulo X". As
observações alimentam a entrevista e a redação; virar decisão de escopo exige
passar pela entrevista.

### Passo 2 — Delegação de investigação (opcional)

Quando o contexto envolver múltiplos repositórios, grande volume de código,
documentação extensa ou pesquisa externa, delegue a investigação a um subagente
— sempre que houver suporte e a tarefa puder ser delimitada com clareza. O
objetivo é preservar o contexto principal: investigação pesada consome atenção
que a entrevista e a redação vão precisar.

**Informe ao subagente:** objetivo específico; escopo da investigação;
artefatos, projetos ou fontes a analisar; resultado esperado; evidências a
apresentar; limitações e perguntas que devem permanecer em aberto.

**Espere de volta uma síntese objetiva contendo:** estrutura e padrões
relevantes; funcionalidades ou comportamentos existentes relacionados;
restrições técnicas observadas; fontes consultadas e principais achados;
possíveis gaps ou perguntas para o usuário; pontos que permanecem incertos.

Limites da delegação:

- A investigação é somente leitura: o subagente não altera artefatos nem código.
- O subagente não define o escopo final e não substitui as perguntas ao usuário.
- O agente principal valida os achados antes de usá-los e conduz a definição do PRD.
- A síntese substitui o conteúdo bruto: não traga a investigação inteira para o contexto principal.
- Sem suporte a subagentes, execute a investigação de forma sequencial.

### Passo 3 — Entrevista iterativa

Não redija nada antes de concluir a entrevista. Ela é guiada pelos gaps que
ainda existirem, não por um script fixo.

**Disciplina de entrevista:**

1. **Um assunto por vez.** Faça uma pergunta focada por vez. Subperguntas
   intimamente relacionadas podem ir juntas, mas nunca agrupe assuntos
   diferentes na mesma mensagem.
2. **Siga os ramos.** Cada resposta fecha um ramo ou abre novos. Quando uma
   resposta revelar algo desconhecido, resolva esse ramo antes de voltar ao
   assunto anterior.
3. **Ofereça uma resposta recomendada** quando fizer sentido, derivada do que
   foi observado no projeto ou dito antes — o usuário aceita rápido ou corrige,
   e ambos os caminhos avançam.
4. **Projeto primeiro.** Se a pergunta pode ser respondida pelo que foi lido no
   passo 1 ou 2, não a faça.
5. **Registre, não invente.** Quando o usuário não souber ou não tiver
   decidido, registre como pergunta em aberto. Nunca cubra um gap com invenção.

**Como decidir a próxima pergunta:** pergunte a si mesmo — "se um colega me
pedisse para descrever este problema agora, onde eu teria que adivinhar ou
hesitar?". Cada ponto de hesitação é um gap; cada gap vira o próximo ramo da
conversa.

**O que a entrevista precisa cobrir:**

1. O problema real, e não apenas a solução inicialmente sugerida.
2. Quem é afetado, em qual contexto e com qual frequência.
3. Perguntas focadas para remover ambiguidades e descobrir gaps.
4. Objetivos, resultados esperados e forma de verificação.
5. O que está dentro do escopo, fora do escopo e adiado — com justificativa para cada exclusão.
6. Requisitos funcionais, expectativas não funcionais observáveis, regras de negócio e prioridades.
7. Comportamentos para fluxos principais, estados vazios, erros, limites e casos de uso relevantes.
8. Premissas, restrições e perguntas que ainda dependem de uma decisão.

(A revisão com o solicitante é o passo 5 deste fluxo.)

**Tratamento de incertezas:**

- Informação desconhecida → pergunta em aberto.
- Ambiguidade que muda materialmente o resultado → bloqueia a aprovação do PRD.
- Ambiguidade que não bloqueia a execução → premissa, com o risco explícito.
- Nunca invente requisito, comportamento, tecnologia ou decisão.
- Quando uma resposta revelar um gap novo, resolva-o ou registre-o antes de
  concluir — gap escondido vira surpresa na implementação.

**Checagem interna antes de redigir.** Responda sem inventar nada; se qualquer
resposta exigir invenção, a entrevista não terminou:

- Qual é o problema real, na perspectiva de quem é afetado?
- Quem são os usuários e o que cada um precisa?
- Quais restrições são não negociáveis?
- Como o sucesso será verificado?
- O que está explicitamente fora do escopo, e por quê?

### Passo 4 — Redação do PRD

Salve o documento em `.specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md`:

- Derive o slug do nome da feature: minúsculas, palavras separadas por hífens
  (ex.: `controle-checkins`, `reembolso-pagamentos`). Crie o diretório se não existir.
- Cada feature tem pasta própria; nunca misture artefatos de features diferentes.
- Preencha todas as seções do template. Escreva "Nenhuma." nas seções sem
  conteúdo — seção omitida é ambiguidade: o leitor não sabe se foi esquecida ou
  intencionalmente vazia.
- Registre o status inicial como `Rascunho`.

### Passo 5 — Revisão com o solicitante

Atualize o status para `Em revisão` e apresente o rascunho. Pergunte:

- Todos os não objetivos estão capturados?
- Há algo faltando ou incorreto?
- Os critérios de sucesso são verificáveis como descritos?

Se o feedback revelar informação nova, gap ou contradição, volte ao passo 3,
continue a entrevista, corrija o documento e reapresente. Repita até a conversa
não revelar mais nada.

Marque `Aprovado` somente quando problema, escopo, requisitos, critérios de
aceitação estiverem definidos e as perguntas críticas estiverem resolvidas
(Gate 1 do fluxo). Enquanto uma ambiguidade material persistir, o PRD
permanece em `Rascunho` ou `Em revisão` com a pergunta registrada em aberto —
nunca aprovado com gap crítico. Quando o PRD for substituído por uma versão
posterior da iniciativa, marque a versão antiga como `Obsoleto`.

### Passo 6 — Encaminhamento

Ao concluir, informe o caminho do artefato e a próxima etapa:

```text
PRD criado em .specs/<slug-da-feature>/PRODUCT-REQUIREMENTS.md

Próximas etapas:
- create-technical-design — recomendado quando houver integrações, migrações,
  alto risco ou múltiplos componentes a coordenar
- create-implementation-plan — para ir direto ao planejamento da execução
  (exige este PRD aprovado)
```

Recomende o design técnico quando a mudança envolver integrações com sistemas
externos, migrações de dados, alto risco ou múltiplos componentes que precisam
ser coordenados. Em mudanças pequenas e de baixo risco, ir direto ao plano é
razoável — o plano registrará as premissas técnicas mínimas no lugar do design.

Quando esta skill for acionada sobre um PRD que já existe (revisão após
reprovação ou mudança de escopo), siga a seção "Revisão de PRD (reentrada)" —
o encaminhamento de uma revisão material inclui a cascata de invalidação.

## Revisão de PRD (reentrada)

Quando o trabalho voltar para esta skill sobre um PRD que já existe —
tipicamente por encaminhamento de um `review` reprovado, ou por mudança de
escopo descoberta à frente no fluxo — não recomece do zero: é uma **revisão**.
O produto já entrevistado continua válido; o problema está localizado.

1. **Reconheça a reentrada:** PRD existente na pasta da feature e um achado ou
   motivação apontando o que está incompleto ou contraditório. Leia o
   `REVIEW.md` quando ele existir — o achado que motivou a volta define o
   alvo da revisão.
2. **Entreviste só sobre o gap:** resolva exatamente o que motivou a volta —
   requisito faltante, contradição, mudança de escopo. Não refaça perguntas
   de produto já respondidas.
3. **Atualize em vez de reescrever:** requisitos novos recebem IDs que
   continuam a sequência existente; requisitos alterados mantêm o ID com o
   texto novo; requisitos removidos ficam registrados no histórico — nunca
   desaparecem em silêncio. Atualize `Last Updated` e acrescente a mudança ao
   histórico.
4. **Classifique o alcance da mudança:**
   - **Editorial** — texto, esclarecimento, sem mudar comportamento, escopo
     ou critérios: nenhum artefato a jusante precisa ser revisitado.
   - **Material** — requisito novo, alterado ou removido, escopo ou critério
     de aceitação mudado: os artefatos a jusante ficam desatualizados.
5. **Revalide com o solicitante** e só então volte a `Aprovado` — o Gate 1
   vale novamente.

**Cascata de invalidação (mudança material):** design técnico e plano
aprovados sobre requisitos que mudaram não continuam válidos por inércia. Ao
encaminhar, declare os requisitos afetados e as etapas que precisam de
revisita:

- `create-technical-design` — revisita a matriz e as decisões (`DEC-NN`)
  ligadas aos requisitos afetados; reaprova (Gate 2 novamente).
- `create-implementation-plan` — atualiza as tarefas amarradas aos requisitos
  afetados; a versão nova do plano substitui a antiga (`Obsoleto`), com as
  fases atualizadas na mesma mudança; reaprova (Gate 3 novamente).
- `implement` — ajusta código e testes do que foi afetado, via tarefas novas
  ou alteradas; o estado registra os desvios.

A rastreabilidade por IDs torna a cascata cirúrgica: só o que está amarrado
aos requisitos mudados é revisitado — o trabalho já validado para requisitos
intactos permanece válido.

## Template do PRD

```markdown
# [Nome da feature ou produto]

| Status       | Rascunho    |
|--------------|-------------|
| Created      | YYYY-MM-DD  |
| Last Updated | YYYY-MM-DD  |

## Histórico de atualizações

| Data       | Alteração      |
|------------|----------------|
| YYYY-MM-DD | Versão inicial |

## Visão geral

3 a 5 frases: o que é, qual problema resolve e para quem.
Não descrever implementação nem mecânica interna.

## Problema e impacto

**Problema:** a lacuna entre o estado atual e o desejado, na perspectiva de quem é afetado.
**Quem é afetado:** perfis, contexto e frequência da ocorrência.
**Impacto se não for resolvido:** consequências concretas, com dados ou evidências quando existirem.

## Usuários e perfis afetados

| Perfil | Contexto de uso | Necessidade principal |
|--------|-----------------|----------------------|
| [perfil] | [quando/onde encontra o problema] | [o que precisa conseguir fazer] |

Uma linha por perfil distinto. Se o mesmo perfil aparece em contextos
diferentes, uma linha por contexto.

## Objetivos e critérios de sucesso

No máximo 2 a 5 objetivos. Cada critério deve ser verificável como
verdadeiro ou falso depois da entrega.

| Objetivo | Critério de sucesso | Forma de verificação |
|----------|--------------------|----------------------|
| [objetivo] | [resultado observável específico] | [como medir ou verificar] |

## Escopo e não objetivos

### Dentro do escopo
Capacidades discretas e verificáveis que este PRD cobre.
- [capacidade]

### Fora do escopo
O que este PRD explicitamente não resolve. Tudo que um leitor poderia
assumir como incluído deve aparecer aqui com justificativa.
- [tema] — [por que foi excluído]

### Adiado
O que ficou reconhecido como válido, mas deliberadamente postergado.
- [tema] — [motivo do adiamento]

## Requisitos funcionais

Prioridades: **Essencial** (bloqueia a entrega), **Importante**
(deve entrar), **Desejável** (entra se couber, sem comprometer os demais).

- **[Essencial|Importante|Desejável]** `[PREFIXO-NN]` O sistema deve [verbo] [objeto] [condição ou resultado esperado].

Regras: um comportamento por requisito (sem "e" — dividir se composto);
verificável como aprovado/reprovado de forma independente; sem tecnologia,
modelo de dados ou estrutura interna; IDs sequenciais com prefixo derivado
do slug da feature (ex.: `controle-checkins` → `CHECK-01`).

## Expectativas não funcionais

Somente quando forem observáveis e relevantes para o resultado
(desempenho, usabilidade, confiabilidade, segurança, compatibilidade...).
Descrever o comportamento esperado, não a tecnologia que o atinge.
- **[EXPECT-NN]** [expectativa observável com condição/limite]

## Regras de negócio e restrições

### Regras de negócio
Regras que definem como o domínio funciona e que a solução deve respeitar.
- [regra]

### Restrições
Limites não negociáveis que cercam a solução (legais, operacionais,
técnicas já decididas).
- [restrição] — [explicação]

## Premissas

Tratadas como verdade para este PRD. Cada premissa deve indicar o risco
caso se revele falsa.
- [premissa] — risco: [o que acontece se for falsa]

## Fluxos e casos de borda

### Fluxos principais
- [fluxo principal, passo a passo do comportamento esperado]

### Estados vazios
- [o que o usuário vê/encontra quando não há dados ou primeiro uso]

### Erros e falhas
- [situação de erro e comportamento esperado]

### Limites
- [comportamento em volumes, tamanhos, quantidades ou frequências extremas]

## Critérios de aceitação

Cada critério descreve um comportamento observável, verificável como
atendido ou não atendido.
1. [critério]

## Perguntas em aberto

Questões que ainda dependem de decisão. Nenhuma pergunta crítica pode
permanecer em aberto para o PRD ser aprovado.

| Pergunta | Por que importa | Status |
|----------|-----------------|--------|
| [pergunta] | [impacto se permanecer sem resposta] | Aberta / Resolvida |
```

## Regras de qualidade

**Verificação de requisitos** — aplique a cada um antes de finalizar:

- [ ] Atômico: um único comportamento por requisito
- [ ] Verificável de forma independente como atendido/não atendido
- [ ] Possui identificador único e prioridade (Essencial/Importante/Desejável)
- [ ] Descreve resultado ou comportamento, não tecnologia ou estrutura interna
- [ ] Não há requisito essencial escondido em observação, exemplo ou nota

**Verificação de escopo:**

- [ ] Toda exclusão de escopo tem justificativa
- [ ] Os não objetivos cobrem tudo que um leitor poderia assumir como incluído
- [ ] Itens dentro do escopo são discretos e verificáveis

**Verificação do documento:**

- [ ] Nenhuma seção exige invenção para ser preenchida
- [ ] Ambiguidades materiais viraram perguntas em aberto (bloqueiam aprovação); não materiais viraram premissas com risco
- [ ] Critérios de sucesso e de aceitação são verificáveis como verdadeiro/falso
- [ ] O PRD só recebe status `Aprovado` com os gaps críticos resolvidos (Gate 1)

## Erros comuns

**Escrever a solução como problema**
Errado: "Precisamos de um painel de status dos pedidos."
Certo: "Clientes não conseguem saber o status atual dos pedidos sem contatar o suporte."

**Critérios de sucesso vagos**
Errado: "Melhorar o engajamento dos usuários."
Certo: "A retenção de usuários ativos em 30 dias passa de 42% para 55%."

**Requisitos com implementação embutida**
Errado: "O sistema deve armazenar as preferências do usuário em cache."
Certo: "O sistema deve manter as preferências do usuário entre sessões."
A tecnologia que atinge o comportamento é decisão do design técnico.

**Não objetivos que o leitor assumiria incluídos**
Se o escopo cobre rastreamento de pedidos, mas não edição de pedidos, "edição
de pedidos" precisa constar em Fora do escopo — não apenas estar ausente da
lista de dentro do escopo. Ausência é ambígua; exclusão explícita não é.

**Confundir restrição com requisito**
Restrição limita *como* o problema pode ser resolvido ("deve estar em
conformidade com a LGPD"). Requisito define *o que* o sistema faz ("deve
permitir excluir os dados da conta"). Mantenha os dois separados.

**Requisito composto com "e"**
Errado: "O sistema deve notificar por e-mail e registrar no histórico."
Certo: dividir em dois requisitos — cada um verificável e priorizado de forma
independente.
