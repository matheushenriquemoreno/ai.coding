---
name: implement
description: >
  Executa o plano de implementação aprovado, uma fase por vez e uma tarefa
  atômica por vez, produzindo código funcional, testado e alinhado ao PRD, ao
  design técnico e aos critérios de aceitação. Use SEMPRE que o usuário pedir
  para implementar, executar o plano ou as fases e tarefas de uma feature
  especificada, continuar uma implementação pendente ou escrever o código de
  uma feature já planejada. Exige IMPLEMENTATION-PLAN.md em status Aprovado e
  o estado em fases/IMPLEMENTATION-STATE.md. Não use para requisitos
  (create-prd), arquitetura (create-technical-design), planejamento
  (create-implementation-plan), validação independente da entrega (review) ou
  correção de bugs fora do plano (fix-bug).
---

# Implementar

## Objetivo

Executar o plano aprovado, produzindo código funcional, testado e alinhado ao
PRD e ao design técnico, quando existir.

A estratégia de testes é obrigatória, mas não exige TDD nem o ciclo
vermelho-verde-refatoração: os testes são derivados dos requisitos e dos
critérios de aceitação, definidos preferencialmente antes de codificar, e o
foco é cobertura adequada, verificações reprodutíveis e ausência de regressão.

**Regras de ouro da execução:**

- **Uma fase por vez.** Selecionada a fase, execute-a até o fim; nunca avance
  silenciosamente para fases posteriores — e só passe à próxima com o review
  da fase atual aprovado.
- **Uma tarefa por vez.** Cada tarefa é preparada, implementada, verificada e
  registrada antes da próxima começar.
- **Implementação não é entrega.** O trabalho só é considerado finalizado
  depois do `review` (Gate 5 do fluxo).

## Quando usar e roteamento

| Situação | Encaminhe para |
|----------|----------------|
| Plano inexistente ou em `Rascunho`/`Em revisão` | `create-implementation-plan` |
| Falta requisito, ou surgiu mudança de comportamento relevante | `create-prd` |
| Contradição técnica ou arquitetura inadequada | `create-technical-design` |
| Ordem ou detalhamento das tarefas insuficiente | `create-implementation-plan` |
| PRD revisado materialmente após a aprovação | interrompa a execução e retome após a revalidação da cascata: `create-implementation-plan` |
| Fase concluída ou escopo planejado completo, aguardando validação | `review` — obrigatório ao fim de **cada** fase |
| Defeito fora do escopo planejado | registre como nova demanda; se bloquear a execução, `fix-bug` |

## Entradas

- `PRODUCT-REQUIREMENTS.md` aprovado.
- `TECHNICAL-DESIGN.md` aprovado, quando existir.
- `IMPLEMENTATION-PLAN.md` aprovado, com os arquivos de fase em `fases/`.
- Estado atual da implementação em `fases/IMPLEMENTATION-STATE.md`, quando a
  execução já tiver iniciado.

## Fluxo de trabalho

### Passo 1 — Validar os padrões do projeto (antes da primeira tarefa)

Antes de implementar qualquer tarefa, identifique e analise as regras e os
padrões existentes no projeto:

- Arquivos de regras e convenções.
- Skills ou instruções específicas do projeto.
- Documentação de contribuição e arquitetura.
- Organização das camadas e responsabilidades.
- Padrões de nomenclatura, tratamento de erros e testes.
- Abstrações e componentes reutilizáveis já existentes.

Precedência: primeiro as **regras explícitas do projeto**, depois os **padrões
consolidados no código** e, na ausência de orientação, boas práticas de
desenvolvimento.

Antes de escrever código, registre: os padrões encontrados; as abstrações que
serão reutilizadas; os arquivos ou componentes que serão alterados; as
premissas adotadas; os possíveis conflitos ou desvios.

O código deve priorizar coesão, baixo acoplamento, legibilidade e facilidade
de manutenção — evitando duplicação, responsabilidades misturadas, acoplamento
desnecessário e abstrações prematuras.

**Se uma regra do projeto ou um padrão existente entrar em conflito com o
requisito, interrompa e registre o conflito antes de continuar.** Resolver por
conta própria esconde a divergência de quem decidiu a regra.

### Passo 2 — Selecionar a fase pendente

1. Leia o `IMPLEMENTATION-PLAN.md` e o `fases/IMPLEMENTATION-STATE.md`.
2. Selecione a próxima fase `Pendente` cujas dependências estejam concluídas.
   Se já houver uma fase `Em execução`, retome-a de onde parou.
3. Abra o arquivo da fase e confirme dependências, escopo, arquivos ou
   componentes afetados e critérios de conclusão.
4. Atualize o estado: fase `Em execução` e registrada como fase ativa.

### Passo 3 — Ciclo por tarefa

**Preparação.** Antes de escrever o código da tarefa, registre: as premissas
adotadas; as abstrações que serão reutilizadas; os arquivos ou componentes
alterados; como a tarefa será verificada; os conflitos previstos. Tarefa mal
preparada vira retrabalho — e mistura de comportamentos.

**Testes antes, vermelho não obrigatório.** Defina os testes a partir dos
requisitos e dos critérios de aceitação da fase, preferencialmente antes de
codificar — sem exigir que o teste falhe inicialmente. O teste existe para
provar o comportamento especificado, não para descrever o código que já existe.

**Implementação mínima.** Implemente o comportamento com a menor alteração
necessária para atender ao critério definido. Melhoria fora do escopo não
entra — vá para "Controle de escopo".

**Gate de verificação.** Execute o gate adequado ao momento:

| Momento | Gate | O que roda |
|---------|------|------------|
| Cada tarefa | Verificação da tarefa | Testes e comandos relacionados à tarefa |
| Última tarefa da fase | Verificação completa da fase | Tudo da fase + critérios de aceitação da fase |
| Última fase do plano | Verificação final | Todas as validações do projeto (build, lint, suíte completa) |

Use os comandos e validações que o projeto já adota (identificados no passo 1)
— não invente processos novos. Falha no gate: **pare, corrija, reexecute.** Não
prossiga com verificação vermelha e não troque a causa do problema por um
contorno.

**Integridade dos testes.** Nenhum teste é removido, ignorado ou enfraquecido
para obter um resultado verde. Se um teste estiver genuinamente errado —
afirmando comportamento que a especificação não pede — pare e registre antes
de alterá-lo; nunca mude teste silenciosamente para passar.

**Adequação dos testes** (com o gate verde, antes de fechar a tarefa):

- **Cobertura:** cada critério de aceitação aplicável da tarefa tem uma
  verificação objetiva — ou uma limitação documentada.
- **Necessidade:** cada teste mapeia para um requisito, critério ou necessidade
  técnica da fase. Teste sem origem no escopo é escopo indevido: remova.
- **Profundidade:** a assertiva falharia sob uma implementação errada plausível?
  Se não, está rasa — fortaleça. Teste verifica **estado, resultado ou
  comportamento**, não apenas que algo foi chamado. "Não lançou erro" só basta
  quando não lançar é exatamente o comportamento especificado.

**Registro e commit.** Feche a tarefa marcando-a como concluída no arquivo da
fase e no `fases/IMPLEMENTATION-STATE.md` — status `Concluída`, evidência da
verificação (comando executado e resultado, arquivo de teste) e desvios, se
houver. Só marque concluída **com evidência existente**.

Quando o projeto usar controle de versão, feche cada tarefa com um **commit
atômico**: código + testes + atualização do arquivo de fase e do estado, tudo
junto. Assim o histórico permite rastrear e reverter tarefa por tarefa, e uma
execução interrompida nunca deixa estado desatualizado. Siga a convenção de
mensagens do projeto; na ausência de uma, commits convencionais
(`tipo(escopo): descrição`) são um bom padrão. Commits são autorização
**local**: envio ao remoto, deploy ou operação destrutiva exige aval explícito
do usuário.

### Passo 4 — Encerramento da fase

- Continue o ciclo até concluir todas as tarefas da fase selecionada.
- A fase só vira `Concluída` quando suas tarefas, testes e critérios de
  aceitação estiverem atendidos — ou quando os desvios estiverem documentados
  e aceitos.
- Atualize o `fases/IMPLEMENTATION-STATE.md`: status da fase, tarefas,
  evidências, bloqueios e desvios acumulados.
- Encaminhe a fase concluída para o `review` — **obrigatório ao fim de cada
  fase**, não apenas no final do plano. Só retome o passo 2 (próxima fase)
  com o veredito da fase atual `Aprovado` ou `Aprovado com ressalvas` aceitas;
  reprovação segue o roteamento do `review`.
- Não inicie a próxima fase sem fechar a atual — e sem o review da atual
  aprovado.

### Passo 5 — Resumo e encaminhamento

Ao encerrar a sessão de execução, entregue um resumo: o que foi feito, o que
foi validado (com as evidências), os desvios registrados, os bloqueios e as
pendências restantes.

Ao concluir cada fase, a próxima etapa é o `review` (escopo: a fase) —
obrigatório antes de qualquer fase seguinte. Quando o escopo planejado estiver
completo (verificação final executada), o `review` final (escopo completo)
conclui o trabalho — a implementação não se considera finalizada por conta
própria.

## Delegação durante a implementação

Tarefas isoladas, análises de testes e verificações de qualidade podem ser
delegadas a um subagente quando tiverem escopo claro e **não alterarem
simultaneamente a mesma área do código**.

**Informe ao subagente:** objetivo; escopo; artefatos e arquivos envolvidos;
resultado esperado; evidências esperadas; limitações e perguntas que devem
permanecer em aberto. Exija de volta uma síntese objetiva — o conteúdo bruto
da análise não precisa migrar para o contexto principal.

O agente principal integra as alterações, confirma os critérios de conclusão,
atualiza o estado da implementação e resolve conflitos. **Nenhuma delegação
autoriza ampliar o escopo ou ignorar as verificações do projeto.** Sem suporte
a subagentes, execute de forma sequencial.

## Controle de escopo

Durante a implementação você vai notar coisas que poderiam ser melhoradas,
refatoradas ou corrigidas. **Não aja sobre elas.** O critério é sempre: "isto
está na definição da minha tarefa?"

- Bug fora do escopo: registre como nova demanda ou trabalho futuro — ou trate
  pelo `fix-bug` se bloquear a execução. Nunca corrija silenciosamente.
- Melhoria descoberta: trabalho futuro ou nova demanda, nunca na entrega atual.
- A existência de um problema relacionado não autoriza incluí-lo na entrega.

## Tratamento de bloqueios

**Pare imediatamente** quando houver:

- Ambiguidade que gere resultados materialmente diferentes.
- Dependência indisponível que não possa ser substituída de forma segura.
- Contradição entre PRD, design, plano e código existente.
- Falha de verificação sem causa compreendida.

Registre o bloqueio no estado (fase/tarefa `Bloqueada`/`Bloqueado`) com o
motivo e o que falta para destravar, e encaminhe pela tabela de roteamento.

Bloqueios menores podem ser registrados e apresentados ao final, desde que não
comprometam os critérios obrigatórios da tarefa.

## Regras de qualidade

- [ ] Nenhuma tarefa foi implementada sem consultar os artefatos aprovados
- [ ] Nenhum requisito ou decisão foi alterado para o código caber no plano
- [ ] Nenhum teste foi removido, enfraquecido ou ignorado para obter verde
- [ ] Os testes derivam dos requisitos e critérios de aceitação, não do código implementado
- [ ] Cada critério de aceitação aplicável tem verificação objetiva ou limitação documentada
- [ ] Os testes verificam estado, resultado ou comportamento — não apenas chamadas de função
- [ ] Tarefas independentes não foram misturadas em uma alteração sem justificativa
- [ ] Nenhuma melhoria fora do escopo foi incluída
- [ ] Todo desvio necessário está registrado com motivo e impacto
- [ ] Toda tarefa marcada como concluída possui evidência de verificação
- [ ] O `fases/IMPLEMENTATION-STATE.md` reflete a realidade (fases, tarefas, evidências, bloqueios)
- [ ] A implementação não foi declarada finalizada — isso é papel do `review`

## Erros comuns

**Teste derivado do código**
Errado: implementar primeiro e depois escrever o teste lendo a própria
implementação, afirmando o que ela já faz.
Certo: o teste deriva do requisito e do critério de aceitação; a
implementação é que se conforma a ele.

**Verde a qualquer custo**
Errado: afrouxar uma assertiva, marcar teste como ignorado ou apagar o caso
que falha.
Certo: teste falhando é sinal, não ruído — corrija a causa ou registre o
conflito com a especificação.

**"Enquanto estou aqui..."**
Errado: refatorar, renomear ou "aproveitar" para corrigir algo que não está
na tarefa.
Certo: registre como trabalho futuro ou nova demanda. Escopo crescente na
implementação é o maior matador de qualidade do fluxo.

**Vazar de fase**
Errado: terminar uma tarefa da fase e já tocar código da fase seguinte "por
conveniência", ou misturar várias tarefas na mesma alteração.
Certo: uma fase por vez, uma tarefa por vez, uma alteração por tarefa.

**Estado desatualizado**
Errado: concluir a tarefa e não registrar evidência, desvio ou bloqueio no
estado — a próxima sessão redescobre (ou refaz) o que já foi feito.
Certo: estado atualizado junto com o fechamento de cada tarefa, no mesmo
commit.

**Implementar de memória**
Errado: "eu já sei o que é para fazer" e escrever código sem reler a fase, o
plano e os critérios.
Certo: a tarefa da fase é a fonte de verdade; o que não está nela precisa ser
trazido para ela — não improvisado no código.
