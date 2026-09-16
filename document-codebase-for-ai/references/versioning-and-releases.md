# Versionamento e releases

## Metadados canonicos

`MANIFEST.json` e a fonte canonica. Todos os arquivos Markdown repetem um
subconjunto no frontmatter para continuarem compreensiveis isoladamente:

```yaml
---
title: Nome do documento
documentation_version: 1.2.0
created_at: 2026-09-14T10:30:00-03:00
last_used_at: 2026-09-20T15:45:00-03:00
last_updated_at: 2026-09-18T09:10:00-03:00
source_revision: repositorio@abc1234
status: current
managed_by: document-codebase-for-ai
---
```

- `created_at`: primeira criacao do arquivo; nunca muda.
- `last_used_at`: ultima execucao concluida da skill sobre o pacote, mesmo sem
  alteracao material.
- `last_updated_at`: ultima mudanca material no conteudo do arquivo.
- `documentation_version`: versao unica do pacote; deve ser igual em todos os
  documentos e no manifesto.
- `source_revision`: revisao Git curta por repositorio. Quando Git nao estiver
  disponivel, use `fingerprint:<sha256-curto>`.
- `status`: `current` quando todas as revisoes registradas correspondem ao codigo
  analisado; `partial` quando uma fonte selecionada nao pode ser coberta; ou
  `stale` quando uma revisao diverge e o pacote ainda nao foi atualizado.

Use data e hora ISO 8601 com timezone. Nao use apenas a data local sem offset.
Obtenha o horario do ambiente no momento da execucao; nenhum timestamp pode
estar no futuro alem de uma tolerancia operacional de cinco minutos.

## Gate de atualidade

Para cada item de `source_repositories`, execute a partir da raiz documentada:

```text
git -C <repositorio> rev-parse --show-toplevel
git -C <repositorio> rev-parse --short HEAD
git -C <repositorio> status --short
```

Confirme que `--show-toplevel` corresponde exatamente a raiz declarada; isso
evita confundir um diretorio comum com o repositorio pai. Compare o hash com
`revision` e avalie em `status --short` apenas mudancas
fora do pacote gerenciado e do bloco de referencia. Revisao diferente ou mudanca
local em area relevante significa que o leitor deve tratar o pacote como
potencialmente obsoleto, consultar o codigo e declarar a limitacao ate que a
documentacao seja atualizada. Se Git nao estiver disponivel, compare o
`fingerprint:<sha256-curto>` pelo mesmo processo usado na geracao.

## Regra de versao

Use `MAJOR.MINOR.PATCH`:

- `1.0.0`: primeira geracao completa do pacote.
- `MINOR`: nova funcionalidade, capacidade, modulo, endpoint, evento,
  integracao, entidade relevante ou regra de negocio.
- `PATCH`: correcao, esclarecimento, atualizacao operacional ou alteracao
  interna sem nova capacidade observavel.
- `MAJOR`: remocao ou mudanca incompativel de capacidade/contrato, redefinicao
  das fronteiras do sistema ou alteracao incompativel no formato do pacote.

Quando mais de uma categoria ocorrer, aplique a maior. Uma execucao sem mudanca
material nao altera a versao.

Uma atualizacao causada apenas por mudanca no protocolo de leitura, navegacao,
visibilidade dos achados ou outra melhoria deste contrato e `PATCH`. O schema 2
permanece inalterado.

## RELEASES.md

Mantenha as releases da mais recente para a mais antiga. Nao reescreva releases
anteriores, exceto para corrigir erro factual com uma nota explicita.

```markdown
## [1.2.0] - 2026-09-18

- Tipo: MINOR
- Codigo analisado: `api@abc1234`, `web@def5678`
- Motivo da versao: nova capacidade de cancelamento de pedido

### Adicionado
- Endpoint e fluxo de cancelamento.

### Alterado
- Estado permitido do pedido e integracao de estorno.

### Removido
- Nenhum.

### Documentos afetados
- `API-AND-CONTRACTS.md`
- `DOMAIN-AND-BUSINESS-RULES.md`
- `INTEGRATIONS-AND-DATA.md`

### Evidencias principais
- [source: src/orders/orders.controller.ts#cancel]
- [source: src/orders/domain/order.ts#cancel]

### Lacunas
- `FND-003` — O requisito `RF-012` exige prazo de retencao, mas nenhum valor foi
  encontrado na configuracao ou no codigo analisado.

### Divergencias documentais
- [`FND-004`](SYSTEM-OVERVIEW.md#fnd-004) — A ADR cita a biblioteca anterior;
  veja a capsula tematica para a fonte autoritativa e a resolucao.

### Limitacoes da analise
- Nenhuma.
```

No fim de `RELEASES.md`, mantenha `## Auditorias sem release`:

```markdown
- 2026-09-20T15:45:00-03:00 — revisao `1.2.0`; nenhuma mudanca material encontrada; codigo `api@abc1234`.
```

## Atualizacao incremental

1. Compare `source_repositories[].revision` do manifesto com o estado atual.
2. Use o historico Git para localizar mudancas quando a revisao anterior ainda
   estiver acessivel.
3. Relacione caminhos alterados as areas e aos documentos registrados em
   `coverage`.
4. Releia dependentes diretos: um contrato pode alterar regra, integracao,
   dados e guia operacional ao mesmo tempo.
5. Calcule a versao depois de classificar o conjunto completo de mudancas.
6. Atualize todos os frontmatters para a mesma versao.
7. Preserve `created_at`; atualize `last_used_at` em todos; atualize
   `last_updated_at` somente onde houve mudanca material.
8. Se a mudanca for estrutural, atualize tambem o bloco gerenciado no arquivo
   de instrucoes escolhido e registre `instruction_references` no manifesto.

## Migracao do schema 1 para o schema 2

Ao encontrar `schema_version: 1`, reavalie cada string de `known_gaps` em vez de
copiar o texto mecanicamente:

1. descarte ausencias que nao tenham obrigacao explicita;
2. converta conflitos entre codigo e documentacao em
   `documentation_divergence`;
3. converta limitacoes da ferramenta em `analysis_limitation` somente quando
   reduzirem a cobertura;
4. converta lacunas reais em `gap`, registrando `required_by` e
   `inspected_sources`;
5. atribua IDs `FND-NNN`, remova `known_gaps` e grave `schema_version: 2`.

Como o contrato do manifesto muda de forma incompativel, a migracao incrementa
a versao MAJOR da documentacao mesmo quando o codigo analisado nao mudou.

Se a revisao anterior nao existir, o repositorio estiver sem Git ou houver
mudancas locais impossiveis de atribuir, faca varredura completa e registre a
limitacao na release.
