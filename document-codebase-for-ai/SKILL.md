---
name: document-codebase-for-ai
description: >
  Analisa um codebase existente e cria ou atualiza uma documentacao modular,
  rastreavel e otimizada para uma IA entender o sistema e trabalhar nele com
  seguranca. Use SEMPRE que o usuario pedir para documentar toda uma API ou
  codebase, mapear arquitetura, modulos, componentes, contratos, integracoes,
  dados, regras de negocio, convencoes ou preparar onboarding/contexto para um
  agente de IA entrar em um projeto novo. Tambem use para atualizar essa
  documentacao apos novas funcionalidades. Nao use para definir uma arquitetura
  futura, criar PRD, planejar implementacao, escrever codigo ou revisar uma
  entrega contra uma especificacao.
compatibility: Requer acesso de leitura ao codebase e permissao de escrita apenas para a documentacao solicitada.
---

# Documentar Codebase para IA

## Objetivo

Transformar um codebase existente em um mapa tecnico confiavel, conciso e
navegavel. O pacote deve permitir que outro agente entenda rapidamente:

- o que o sistema faz e como esta dividido;
- onde cada responsabilidade vive;
- quais contratos, regras e integracoes precisam ser preservados;
- como configurar, validar e operar o projeto;
- onde procurar antes de alterar um comportamento.

A documentacao descreve o sistema atual. Nao proponha uma arquitetura futura e
nao trate convencoes inferidas como regras permanentes.

## Limites e roteamento

| Pedido | Encaminhamento |
|---|---|
| Descrever o codebase existente para onboarding de IA | Continue nesta skill |
| Definir como uma funcionalidade futura sera arquitetada | `create-technical-design` |
| Criar ou alterar requisitos de produto | `create-prd` |
| Planejar ou implementar uma mudanca | Skill de planejamento ou implementacao aplicavel |
| Avaliar conformidade de uma entrega | `review` |

Leia `AGENTS.md` e regras equivalentes para respeitar o projeto. A skill pode
criar ou atualizar **somente o bloco gerenciado de referencia** descrito em
`references/instruction-reference.md`; nunca reescreva regras existentes.
Quando nao houver `AGENTS.md`, `CLAUDE.md` ou `CLOUD.md` na raiz do codebase,
crie um `AGENTS.md` minimo com apenas a referencia ao indice. O conteudo visivel
desse bloco deve ser exatamente um titulo `## Contexto do codebase para IA` e
uma linha `Leia **obrigatoriamente** o Indice de contexto: ...`. Nao coloque no
`AGENTS.md` a ordem completa, versao, historico ou explicacoes; esses detalhes
pertencem ao `docs/ai-context/README.md`.

## Contrato de saida

Crie ou atualize `docs/ai-context/`. Antes de redigir, leia integralmente
`references/output-contract.md` e `references/versioning-and-releases.md`.

O pacote obrigatorio e:

1. `README.md`
2. `SYSTEM-OVERVIEW.md`
3. `CODEBASE-MAP.md`
4. `API-AND-CONTRACTS.md`
5. `DOMAIN-AND-BUSINESS-RULES.md`
6. `INTEGRATIONS-AND-DATA.md`
7. `ENGINEERING-GUIDE.md`
8. `RELEASES.md`
9. `MANIFEST.json`

Mantenha exatamente esses nove artefatos gerenciados. Nao crie sidecars como
`FINDINGS.md`, `CONTEXT-RECEIPT.md` ou logs de leitura. Preserve arquivos
humanos preexistentes fora do contrato e nao os trate como gerenciados.

Use Markdown direto, tabelas compactas e diagramas Mermaid somente quando
reduzirem ambiguidade. O indice deve continuar curto, mas precisa funcionar
como um protocolo operacional de onboarding: links soltos ou uma lista de
titulos nao sao suficientes para orientar outro agente a ler o pacote.

Cada documento tem uma responsabilidade principal para evitar repeticao:

- `README.md`: fronteira, atualidade, roteamento, cobertura e resumo dos achados;
- `SYSTEM-OVERVIEW.md`: arquitetura, dependencias e fluxos ponta a ponta;
- `CODEBASE-MAP.md`: localizacao, entrypoints, testes e pontos de alteracao;
- documentos tematicos: somente contratos, regras, dados ou operacao de sua
  responsabilidade.

Quando uma informacao ja estiver explicada no documento proprietario, use um
link relativo para a secao canonica em vez de repetir o detalhe.

O `README.md` deve conter uma secao chamada `## Protocolo de leitura para
agentes`. Essa secao nao e um indice opcional. Inclua as subsecoes
`### Verificar atualidade do pacote`, `### Leitura minima por tipo de tarefa` e
`### Recibo de contexto`. O agente deve ler o indice integralmente, verificar a
revisao, localizar a tarefa no mapa, ler as secoes tematicas completas
selecionadas e abrir as evidencias relevantes antes de concluir. Leitura
dirigida e valida; uma linha isolada de busca nao substitui a secao que a
contextualiza.

## Fonte de verdade e evidencia

Use esta precedencia:

1. contratos executaveis e comportamento validado;
2. codigo, testes e configuracao ativa;
3. especificacoes e ADRs vigentes;
4. READMEs e documentacao auxiliar;
5. inferencia tecnica claramente identificada.

Quando fontes divergirem, descreva a divergencia e siga o codigo ou contrato
executavel. Nunca silencie a diferenca nem invente o comportamento pretendido.

Classifique afirmacoes relevantes como:

- `Confirmado`: observado em codigo, teste, configuracao ativa ou execucao;
- `Documentado`: existe apenas em documentacao ainda nao confirmada;
- `Inferido`: conclusao tecnica plausivel que precisa de validacao.

Ausencia nao e, por si so, uma lacuna. Antes de criar um achado, procure a
obrigacao correspondente em requisito aprovado, contrato executavel, ADR
vigente ou no escopo solicitado pelo usuario. Registre a ausencia como
comportamento atual quando nenhuma fonte exigir outra coisa. Por exemplo,
usar os defaults de uma biblioteca ou manter telemetria apenas em memoria nao
e pendencia sem uma obrigacao explicita de configurar ou exportar esses dados.

Classifique achados em `MANIFEST.json` com a taxonomia discriminada definida em
`references/output-contract.md`:

- `gap`: uma informacao ou capacidade necessaria esta ausente. Exige uma fonte
  explicita em `required_by` e o registro do que foi verificado em
  `inspected_sources`;
- `documentation_divergence`: duas fontes ativas discordam. Indique qual fonte
  e autoritativa segundo a precedencia acima, quais fontes conflitam e a
  resolucao documental sugerida;
- `analysis_limitation`: uma fonte relevante nao pode ser analisada e isso
  reduz de fato a cobertura solicitada. Informe as fontes bloqueadas e se o
  impacto e `partial` ou `blocking`.

Nao transforme risco, oportunidade de melhoria ou recomendacao em achado, a
menos que o usuario tenha solicitado esse tipo de analise. Divergencia
documental nao e lacuna de implementacao. Limitacao da ferramenta nao e gap do
projeto. Um artefato inacessivel e irrelevante para a cobertura pedida nao
entra em `findings`; mencione-o apenas no relato final se isso for util.

Associe fatos relevantes a evidencias no formato
`[source: caminho/relativo.ext#Simbolo]`. O caminho deve ser relativo a raiz do
codebase documentado; em um sistema com varios repositorios, inclua sempre o
prefixo registrado em `MANIFEST.json` (por exemplo,
`api/src/auth/auth.controller.ts#AuthController`). Prefira caminho e simbolo a
numero de linha, pois linhas mudam com frequencia.

Use links Markdown relativos para navegacao entre documentos e para artefatos
que o protocolo manda abrir. Reserve `[source: ...]` para evidencia. Evidencia
de afirmacao factual deve apontar para um arquivo e, quando o arquivo contiver
mais de um comportamento relevante, para um simbolo ou titulo. Diretorios sao
aceitos apenas como inventario no `CODEBASE-MAP.md` e em `coverage.source_paths`.

Todo achado deve aparecer no resumo do `README.md`, repetindo `summary` e
`impact`, e em pelo menos um documento
tematico associado a cada area afetada; o `MANIFEST.json` continua sendo a fonte
estruturada, mas nao pode ser o unico lugar com a explicacao. Mantenha uma
capsula completa unica em um dos documentos tematicos, contendo ID, resumo,
comportamento autoritativo ou ausencia/limitacao confirmada, impacto, fontes,
resolucao sugerida quando aplicavel e links para as secoes canonicas. Para
`documentation_divergence`, repita literalmente `authoritative_source`, cada
item de `conflicting_sources` e `suggested_resolution` para permitir validacao
de consistencia. Nos demais documentos associados a areas afetadas, inclua
somente o ID, um resumo curto e um link para a capsula proprietaria.

## Seguranca da coleta

- Respeite `.gitignore` e exclua dependencias, caches, builds, binarios,
  cobertura, artefatos gerados e dados de usuario.
- Nao descarte automaticamente documentos binarios. Quando um PDF ou outro
  artefato documental for relevante para requisitos, contratos ou decisoes,
  tente le-lo com uma ferramenta disponivel sem alterar o arquivo. Se nao for
  possivel e a cobertura for afetada, registre `analysis_limitation`; se for
  complementar e nao afetar a cobertura, nao o promova a achado.
- Nao leia nem reproduza valores de `.env`, cofres, certificados, chaves,
  tokens, cookies ou credenciais. Registre apenas o nome e a finalidade de uma
  variavel quando isso estiver comprovado em exemplos ou codigo.
- Nao execute migracoes, deploys, seeds destrutivos ou comandos que alterem o
  ambiente. Validacoes em runtime devem ser seguras, locais e opcionais.
- Nao modifique codigo-fonte durante a documentacao.

## Fluxo de trabalho

### 1. Delimitar o sistema

1. Localize a raiz solicitada e eventuais repositorios aninhados.
2. Leia regras locais, READMEs, manifestos, arquivos de workspace, CI e
   contratos publicados.
3. Identifique aplicacoes executaveis, bibliotecas, servicos, interfaces de
   usuario, workers e infraestrutura.
4. Pergunte somente quando uma fronteira de produto ou repositorio nao puder
   ser descoberta no workspace.

Se disponivel, execute `scripts/inventory_codebase.py <raiz>` para obter um
inventario inicial. O inventario orienta a investigacao; ele nao substitui a
leitura do codigo.

Para cada repositorio Git, capture a revisao e as mudancas locais com:

```text
git -C <repositorio> rev-parse --short HEAD
git -C <repositorio> status --short
```

Compare a revisao com `source_repositories[].revision`. Se ela divergir, ou se
houver mudancas locais nas areas relevantes, trate o pacote existente como
potencialmente obsoleto, consulte o codigo e amplie a varredura antes de
atualizar a documentacao. Use a hora local real informada pelo ambiente, com
timezone; nunca estime uma data futura.

Ao produzir ou atualizar o pacote, trate a navegacao do `README.md` como parte
do contrato de uso. O protocolo deve orientar a seguinte sequencia:

1. ler o proprio `README.md` integralmente para identificar fronteira, revisao,
   cobertura, roteamento e achados;
2. executar o gate de atualidade para cada repositorio e comparar o resultado
   com o manifesto;
3. usar `CODEBASE-MAP.md` para localizar a area e abrir em
   `SYSTEM-OVERVIEW.md` apenas as secoes de arquitetura ou fluxo que afetem a
   tarefa;
4. selecionar os documentos tematicos pela tabela de leitura minima; busca por
   termo, simbolo ou ID e permitida, desde que o agente leia a secao completa
   delimitada por titulos, nao apenas as linhas encontradas;
5. consultar o codigo, os testes e a configuracao apontados pelas evidencias;
6. registrar no relato final um recibo curto com revisao verificada, documentos
   e secoes consultados, evidencias abertas e omissoes relevantes.

No `README.md`, a subsecao `### Recibo de contexto` deve conter apenas a
instrucao e este formato, nunca um registro preenchido:

```text
Recibo de contexto
- Estado: completo | incompleto
- Revisao verificada: <repositorio@revisao>
- Documentos integrais: <lista>
- Secoes completas: <documento#titulo>
- Evidencias abertas: <arquivo#simbolo>
- Omissoes ou bloqueios: nenhum | <lista>
```

Nao registrar esse recibo em `## Notas humanas`: essa secao e contexto duravel
do projeto, nao telemetria de execucao. Um documento nao selecionado por ser
irrelevante nao torna o contexto incompleto. Se um documento ou evidencia
selecionado nao puder ser aberto, o agente deve declarar a limitacao e nao
apresentar a analise como cobertura completa.

### 2. Mapear arquitetura e navegacao

Documente unidades implantaveis, modulos ou bounded contexts, responsabilidades,
dependencias, entrypoints e fluxos principais. Para cada area, responda:

- para que serve;
- de quem depende e quem depende dela;
- quais dados ou contratos controla;
- onde um agente deve procurar para alterar esse comportamento;
- quais testes protegem a area.

Nao liste toda classe ou funcao. Inclua um elemento folha apenas quando ele
representar regra de negocio, contrato, integracao, risco ou extensao importante.

### 3. Mapear contratos e regras

Inspecione superficies HTTP, GraphQL, RPC, eventos, filas, webhooks, CLI e
servidores locais. Registre autenticacao, autorizacao, validacao, formatos,
erros, paginacao, idempotencia e compatibilidade quando aplicaveis.

Extraia regras de negocio de entidades, servicos, casos de uso, validadores,
politicas e testes. Atribua IDs estaveis `BR-NNN`, descreva condicao, resultado,
excecoes e evidencia. Nao converta detalhe tecnico comum em regra de negocio.

### 4. Mapear integracoes, dados e operacao

Registre sistemas externos, bancos, cache, filas, armazenamento, provedores,
formatos e ownership dos dados. Inclua timeout, retry, idempotencia e falhas
somente quando houver evidencia. Se a aplicacao nao configurar uma dessas
politicas, descreva objetivamente o comportamento observado; so registre
`gap` quando uma fonte aprovada exigir configuracao explicita.

Documente onboarding leve: requisitos, comandos oficiais, configuracao por
nome de variavel, testes, migracoes, observabilidade, seguranca, CI/CD e
convencoes consolidadas. Nunca copie valores secretos.

### 5. Gerar ou atualizar incrementalmente

Se o pacote nao existir, gere a revisao `1.0.0`. Se existir:

1. Leia `MANIFEST.json`, os metadados de todos os documentos e `RELEASES.md`.
2. Se `schema_version` for `1`, migre `known_gaps` para a taxonomia do schema
   `2`: descarte falsos positivos, converta conflitos documentais e mantenha
   somente limitacoes que reduzam cobertura. A mudanca de formato exige uma
   nova versao MAJOR da documentacao, mesmo sem alteracao no codigo-fonte.
3. Compare revisoes Git e areas de origem registradas.
4. Quando o historico Git permitir, encontre arquivos alterados desde a revisao
   registrada; caso contrario, faca uma nova varredura completa.
5. Reanalise as areas alteradas e tambem os documentos que dependem delas.
6. Preserve literalmente qualquer secao `## Notas humanas`.
7. Preserve IDs `FND-NNN` dos achados que continuam ativos e use o proximo
   numero para novos achados.
8. Atualize `last_used_at` em todos os artefatos a cada execucao.
9. Atualize `last_updated_at` somente nos artefatos cujo conteudo mudou.
10. Aumente a versao apenas quando houver mudanca documental material, seguindo
   `references/versioning-and-releases.md`.
11. Registre a release ou, sem mudanca material, uma auditoria sem release.
12. Depois de gerar o pacote, aplique a politica de referencia em
    `AGENTS.md`, `CLAUDE.md` ou `CLOUD.md`:
    - se nenhum arquivo existir, crie `AGENTS.md` com o bloco gerenciado;
    - se existir, escolha `AGENTS.md` antes de `CLAUDE.md` e `CLOUD.md`;
    - se a referencia da skill estiver ausente, adicione o bloco sem tocar no
      restante do arquivo;
    - se houver mudanca estrutural, atualize no bloco a revisao, a data e o
      caminho relativo do indice;
    - se nao houver mudanca estrutural e a referencia ja estiver atualizada,
      mantenha o arquivo intacto;
    - registre no `MANIFEST.json` qual arquivo foi criado/alterado e na
      `RELEASES.md` a atualizacao da referencia quando aplicavel.

Use o auxiliar `scripts/update_instruction_reference.py` com `--apply` para
evitar edicoes manuais acidentais. Considere estrutural qualquer adicao,
remocao ou mudanca de modulo, endpoint, evento, integracao, modelo de dados,
regra de negocio, entrypoint, fluxo de deploy ou fronteira de repositorio.

### 6. Validar antes de concluir

Execute:

```text
python <skill>/scripts/validate_documentation.py docs/ai-context --source-root <raiz>
```

Corrija falhas antes de entregar. Depois, confira manualmente:

- todas as unidades executaveis e fronteiras relevantes estao cobertas;
- contratos e regras possuem evidencias;
- achados tem classificacao, base e impacto coerentes;
- ausencias sem obrigacao explicita nao foram promovidas a `gap`;
- divergencias documentais e limitacoes de analise nao aparecem como lacunas;
- cada achado esta resumido no indice e explicado em documento tematico, sem
  depender exclusivamente do manifesto;
- links e ordem de leitura funcionam;
- o gate de atualidade e o recibo de contexto estao presentes no indice;
- evidencias factuais apontam para arquivos, nao apenas diretorios;
- metadados e revisao sao consistentes em todo o pacote;
- `RELEASES.md` explica o que mudou e por que a versao subiu;
- `AGENTS.md`, `CLAUDE.md` ou `CLOUD.md` contem a referencia atualizada quando
  a skill foi incluida ou quando houve mudanca estrutural;
- nenhum segredo ou dado pessoal foi reproduzido.

## Relato final

Informe ao usuario:

- caminho do indice;
- revisao anterior e atual;
- documentos criados ou atualizados;
- funcionalidades e areas afetadas;
- achados por classificacao e sua base;
- validacoes executadas e limitacoes.

Nao declare cobertura completa se houver repositorios inacessiveis, contratos
nao encontrados ou validacao bloqueada.
