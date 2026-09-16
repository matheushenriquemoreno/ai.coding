# Contrato do pacote de documentacao

## Estrutura obrigatoria

### README.md

- Resumo executivo em ate duas telas.
- Finalidade do sistema e principais usuarios/atores, quando comprovados.
- Repositorios e unidades executaveis.
- Secao `Protocolo de leitura para agentes`, deixando claro que a leitura e
  operacional e deve ocorrer antes de diagnosticar, propor ou alterar o
  codebase.
- Subsecao `Verificar atualidade do pacote`, com os comandos
  `git -C <repositorio> rev-parse --short HEAD` e
  `git -C <repositorio> status --short`, comparacao com o manifesto e conduta
  quando revisao ou mudancas locais divergirem.
- Sequencia base dirigida: ler o `README.md` integralmente, localizar a area em
  `CODEBASE-MAP.md`, abrir as secoes relevantes de `SYSTEM-OVERVIEW.md` e dos
  documentos tematicos e confirmar as evidencias.
- Para cada documento, motivo para le-lo, decisoes que ele apoia e acao
  esperada do agente depois da leitura.
- Subsecao `Leitura minima por tipo de tarefa`. Busca por termo, simbolo ou ID
  pode selecionar a leitura, mas o agente deve abrir a secao completa delimitada
  por titulos; linhas isoladas de busca nao contam como contexto suficiente.
- Subsecao `Recibo de contexto`, exigindo no relato final revisao verificada,
  documentos e secoes consultados, evidencias abertas e omissoes relevantes.
- Regra para declarar contexto incompleto apenas quando um documento ou
  evidencia selecionado estiver inacessivel; arquivo nao selecionado por ser
  irrelevante nao e uma lacuna.
- Tabela de cobertura: area, estado, documento e evidencia principal.
- Revisao atual, codigo analisado, ultima utilizacao e achados que afetem a
  compreensao ou a cobertura.
- `summary` e `impact` de cada achado com link relativo direto para a capsula
  completa em um documento tematico; nao direcione o leitor apenas ao
  `MANIFEST.json`.

A subsecao `Recibo de contexto` contem somente este template de resposta:

```text
Recibo de contexto
- Estado: completo | incompleto
- Revisao verificada: <repositorio@revisao>
- Documentos integrais: <lista>
- Secoes completas: <documento#titulo>
- Evidencias abertas: <arquivo#simbolo>
- Omissoes ou bloqueios: nenhum | <lista>
```

O agente preenche o template no proprio relato; o indice nunca acumula recibos.

### SYSTEM-OVERVIEW.md

- Contexto e limites do sistema.
- Aplicacoes, servicos, workers, interfaces e infraestrutura.
- Arquitetura observada e direcao das dependencias.
- Fluxos ponta a ponta mais importantes.
- Diagrama Mermaid apenas quando melhorar a compreensao.
- Decisoes e riscos observados, sem criar arquitetura futura.

### CODEBASE-MAP.md

Para cada area relevante, registre:

| Area | Responsabilidade | Entrypoint | Dependencias | Contratos/dados | Testes | Onde alterar | Evidencia |
|---|---|---|---|---|---|---|---|

Inclua uma secao "Onde procurar por tarefa" para autenticacao, regras de
negocio, contratos, persistencia, UI, integracoes, configuracao e testes.

### API-AND-CONTRACTS.md

Separe contratos publicos, internos e locais. Cubra, quando existirem:

- HTTP/REST, GraphQL e RPC;
- eventos, filas e webhooks;
- interfaces de CLI e jobs;
- servidores locais ou temporarios.

Para HTTP, use uma tabela com metodo, rota, acesso, entrada, sucesso, erros,
implementacao e evidencia. Registre autenticacao, autorizacao, validacao,
paginacao, idempotencia e versionamento apenas quando aplicaveis.

Nao chame um servidor local/temporario de API publica sem evidencia.

### DOMAIN-AND-BUSINESS-RULES.md

- Glossario do dominio.
- Casos de uso e atores.
- Entidades, valores, invariantes e transicoes de estado.
- Permissoes e limites de ownership.
- Regras numeradas `BR-001`, `BR-002` etc.

Formato minimo de regra:

| ID | Contexto/condicao | Resultado obrigatorio | Excecoes | Estado | Evidencia |
|---|---|---|---|---|---|

Mantenha IDs existentes durante atualizacoes. Novas regras recebem o proximo ID;
regras removidas permanecem na release, nao no catalogo ativo.

### INTEGRATIONS-AND-DATA.md

- Sistemas e provedores externos.
- Bancos, colecoes/tabelas, cache, filas e armazenamento.
- Ownership e ciclo de vida dos dados.
- Mapeamentos entre modelos internos e externos.
- Falhas, timeout, retry, idempotencia e consistencia comprovados.
- Variaveis de ambiente somente por nome e finalidade.

### ENGINEERING-GUIDE.md

- Pre-requisitos e inicio rapido.
- Comandos oficiais de build, execucao, testes, lint e typecheck.
- Configuracao e migracoes seguras.
- Convencoes observadas e fonte de cada regra.
- Seguranca, privacidade e observabilidade.
- CI/CD e deploy em nivel operacional, sem segredos.
- Checklist curto antes de modificar uma area.

### RELEASES.md

Siga `versioning-and-releases.md`. Explique o que mudou, o motivo da versao,
documentos afetados, evidencias e achados por classificacao. Inclua auditorias
sem release.

### MANIFEST.json

Use este formato:

```json
{
  "schema_version": 2,
  "generated_by": "document-codebase-for-ai",
  "documentation_version": "1.0.0",
  "language": "pt-BR",
  "created_at": "2026-09-14T10:30:00-03:00",
  "last_used_at": "2026-09-14T10:30:00-03:00",
  "last_updated_at": "2026-09-14T10:30:00-03:00",
  "status": "current",
  "source_repositories": [
    {
      "path": ".",
      "revision": "abc1234",
      "dirty": false
    }
  ],
  "exclusions": ["node_modules", "bin", "obj", "dist"],
  "documents": [
    "README.md",
    "SYSTEM-OVERVIEW.md",
    "CODEBASE-MAP.md",
    "API-AND-CONTRACTS.md",
    "DOMAIN-AND-BUSINESS-RULES.md",
    "INTEGRATIONS-AND-DATA.md",
    "ENGINEERING-GUIDE.md",
    "RELEASES.md"
  ],
  "coverage": [
    {
      "area": "rate-limit",
      "status": "confirmed",
      "documents": ["API-AND-CONTRACTS.md"],
      "source_paths": ["src/auth"]
    }
  ],
  "findings": [
    {
      "id": "FND-001",
      "type": "documentation_divergence",
      "summary": "A ADR cita uma biblioteca diferente da implementacao ativa.",
      "impact": "O comportamento executavel esta confirmado, mas a ADR pode induzir manutencoes incorretas.",
      "affected_areas": ["rate-limit"],
      "authoritative_source": "src/auth/rate-limit.ts#RateLimiter",
      "conflicting_sources": ["docs/adr/ADR-004.md"],
      "suggested_resolution": "Atualizar a ADR para refletir a implementacao ativa."
    }
  ],
  "instruction_references": [
    {
      "path": "AGENTS.md",
      "kind": "AGENTS.md",
      "action": "created",
      "reference_path": "docs/ai-context/README.md",
      "documentation_version": "1.0.0",
      "last_structural_update": "2026-09-14T10:30:00-03:00"
    }
  ]
}
```

Use caminhos relativos a raiz documentada. Nunca grave caminhos absolutos da
maquina no pacote.

`instruction_references` registra a referencia gerenciada em `AGENTS.md`,
`CLAUDE.md` ou `CLOUD.md`. O arquivo de instrucoes fica na raiz do codebase e
nao precisa ser copiado para `docs/ai-context/`.

O pacote contem exatamente os oito Markdown obrigatorios e o manifesto. Nao
crie `FINDINGS.md`, `CONTEXT-RECEIPT.md`, log de uso ou outro sidecar. Nao
remova arquivos humanos preexistentes; apenas deixe-os fora da lista gerenciada.

## Ownership e navegacao

Evite que o mesmo detalhe seja mantido em varios lugares:

| Documento | Conteudo proprietario |
|---|---|
| `README.md` | fronteira, atualidade, roteamento, cobertura e resumo dos achados |
| `SYSTEM-OVERVIEW.md` | arquitetura, direcao das dependencias e fluxos ponta a ponta |
| `CODEBASE-MAP.md` | localizacao, entrypoints, testes e pontos de alteracao |
| `API-AND-CONTRACTS.md` | contratos, rotas, mensagens, schemas e compatibilidade |
| `DOMAIN-AND-BUSINESS-RULES.md` | termos, atores, invariantes, permissoes e regras `BR-*` |
| `INTEGRATIONS-AND-DATA.md` | provedores, dados, ownership, persistencia e falhas |
| `ENGINEERING-GUIDE.md` | configuracao, comandos, convencoes, seguranca e operacao |
| `RELEASES.md` | historico imutavel das revisoes do pacote |

Quando outro documento precisar do detalhe, escreva apenas o contexto necessario
e use link Markdown relativo para a secao proprietaria. Caminhos mencionados como
destino de leitura tambem devem ser links relativos e validos a partir do arquivo
atual.

## Schema v2 de achados

`findings` substitui `known_gaps`. Ausencia observada nao entra nessa lista sem
uma obrigacao ou impacto de cobertura demonstravel. Cada item usa ID estavel
`FND-NNN`, um dos tipos abaixo e estes campos comuns:

- `id`: identificador unico, preservado enquanto o achado continuar ativo;
- `type`: `gap`, `documentation_divergence` ou `analysis_limitation`;
- `summary`: fato curto, sem linguagem especulativa;
- `impact`: consequencia concreta para entendimento, manutencao ou cobertura;
- `affected_areas`: uma ou mais areas existentes em `coverage[].area`.

Os campos que contem fontes usam `caminho/relativo.ext#Simbolo`; o simbolo e
opcional. Em repositorios aninhados, qualifique o caminho com o prefixo de
`source_repositories[].path`.

### `gap`

Use somente quando uma fonte aprovada ou o escopo solicitado exigir algo que
nao foi encontrado. Exige:

- `required_by`: lista nao vazia de requisitos, contratos ou ADRs relativos;
  quando a obrigacao vier apenas do pedido atual, use `user-request: descricao`;
- `inspected_sources`: lista nao vazia dos caminhos inspecionados para confirmar
  a ausencia.

### `documentation_divergence`

Use quando fontes ativas discordarem, sem transformar o conflito em defeito do
codigo. Exige:

- `authoritative_source`: fonte unica escolhida pela precedencia da skill;
- `conflicting_sources`: lista nao vazia das fontes desatualizadas ou
  conflitantes;
- `suggested_resolution`: ajuste documental recomendado, sem implementa-lo.

### `analysis_limitation`

Use somente quando uma fonte relevante nao puder ser analisada e isso reduzir a
cobertura. Exige:

- `blocked_sources`: lista nao vazia dos artefatos inacessiveis;
- `coverage_impact`: `partial` ou `blocking`.

Um documento binario complementar ou uma ferramenta indisponivel sem impacto
na cobertura nao gera item em `findings`. Registre isso apenas no relato final,
quando for relevante para o usuario.

Pacotes com `schema_version: 1` devem ser migrados na proxima execucao. A
remocao de `known_gaps` e a adocao de `findings` constituem mudanca incompativel
e incrementam a versao MAJOR da documentacao.

## Visibilidade humana dos achados

O manifesto e canonico para processamento por maquina, mas nao substitui a
explicacao navegavel. Cada `FND-NNN` deve:

1. aparecer no resumo do `README.md`, repetindo `summary` e `impact` e com link
   relativo para o detalhe;
2. aparecer em pelo menos um documento listado em `coverage[].documents` para
   cada area afetada;
3. ter exatamente uma capsula completa em um desses documentos, repetindo `summary`,
   `impact` e os campos especificos do tipo;
4. apontar para as secoes canonicas relacionadas quando o comportamento correto
   estiver detalhado em outro documento.

Para `documentation_divergence`, a capsula deve declarar o comportamento
autoritativo em linguagem direta e repetir literalmente `authoritative_source`,
todos os `conflicting_sources` e `suggested_resolution`. Isso torna inconsistencias
detectaveis sem obrigar o leitor a abrir primeiro o JSON.

Mantenha uma unica capsula completa, no documento proprietario do assunto. Em
outros documentos necessarios para cobrir as areas afetadas, escreva apenas o
ID, um resumo curto e um link relativo para a capsula. A subsecao `Recibo de
contexto` do indice tambem e somente um template operacional; nenhum recibo
preenchido entra no pacote.

## Evidencia e legibilidade

- Use `[source: caminho/relativo.ext#Simbolo]` perto da afirmacao sustentada.
- O caminho e sempre relativo a raiz do sistema. Em codebases com repositorios
  aninhados, use o prefixo exato de `source_repositories[].path`; nunca deixe
  `src/...` ambiguo quando houver mais de um repositorio.
- Uma tabela pode compartilhar evidencia quando todas as celulas vierem da
  mesma fonte.
- Evidencias factuais devem apontar para arquivos. Diretorios sao aceitos apenas
  como inventario em `CODEBASE-MAP.md` e em `coverage[].source_paths`.
- Quando um arquivo contiver varios comportamentos, inclua o simbolo do codigo
  ou o titulo do documento depois de `#`; prefira isso a numero de linha.
- Use links Markdown relativos para navegacao. `[source: ...]` nao substitui um
  link quando o protocolo espera que o leitor abra outro documento.
- Nao cite arquivo que nao existe.
- Separe observacao de recomendacao, lacuna de divergencia documental e
  limitacao da analise.
- Nao classifique como `gap` uma configuracao ausente quando defaults validos
  governarem o comportamento e nenhuma fonte exigir configuracao explicita.
- Prefira nomes do dominio e frases curtas a jargao generico.
- Preserve uma secao `## Notas humanas` sem altera-la durante atualizacoes.
- Nunca grave recibos de leitura ou historico de execucao em `## Notas humanas`;
  eles pertencem ao relato do agente que consumiu o pacote.

## Idioma

Use o idioma predominante da documentacao ativa. Se houver mistura sem maioria
clara, pergunte ao usuario. Preserve nomes de tipos, rotas, eventos e simbolos
do codigo no idioma original.
