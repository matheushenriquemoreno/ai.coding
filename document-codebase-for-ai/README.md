# document-codebase-for-ai

Skill para criar e manter um pacote de documentacao que ajude agentes de IA a
entender um codebase novo antes de trabalhar nele.

Ela mapeia o sistema existente — aplicacoes, APIs, modulos, componentes,
contratos, regras de negocio, dados, integracoes, seguranca, testes, operacao e
convencoes — com evidencias que apontam para os locais relevantes do codigo.

## Quando usar

Use para pedidos como:

- "documente toda esta API para uma IA";
- "mapeie este codebase e diga onde cada responsabilidade vive";
- "crie um onboarding tecnico para um agente novo";
- "atualize a documentacao de contexto depois desta funcionalidade".

Nao use para desenhar uma solucao futura, criar requisitos ou implementar
codigo. A skill pode criar ou ajustar somente o bloco gerenciado de referencia
em `AGENTS.md`, `CLAUDE.md` ou `CLOUD.md`; o restante desses arquivos e
preservado. A referencia visivel nesses arquivos e propositalmente minima:
titulo `## Contexto do codebase para IA` e uma instrução para ler
**obrigatoriamente** `docs/ai-context/README.md`.

## Saida

A skill gera `docs/ai-context/`, com um indice curto e documentos tematicos.
O `README.md` gerado contem um `Protocolo de leitura para agentes`: a ordem de
leitura e uma instrucao operacional, nao apenas uma lista de links. O agente le
o indice integralmente, confere a revisao Git, usa o mapa para selecionar secoes
tematicas completas e confirma as evidencias no codigo. Busca dirigida e valida;
ler apenas a linha encontrada nao e.

Ao concluir, o agente registra na propria resposta um recibo curto com revisao,
secoes consultadas, evidencias abertas e omissoes. Esse historico nunca e salvo
em `## Notas humanas`.
Cada documento possui metadados com:

- data de criacao;
- data da ultima utilizacao da skill;
- data da ultima alteracao de conteudo;
- revisao atual da documentacao;
- revisao ou fingerprint do codigo analisado.

`RELEASES.md` detalha cada revisao. Uma nova funcionalidade incrementa a versao
minor, uma correcao documental incrementa patch e uma mudanca incompativel no
contrato da documentacao incrementa major. Executar a skill sem encontrar
mudancas atualiza a ultima utilizacao, mas nao cria uma nova versao.

O manifesto atual usa `schema_version: 2` e a lista tipada `findings`. Pacotes
anteriores com `known_gaps` sao migrados durante a proxima execucao, com
reavaliacao de cada item para evitar falsos positivos.

Cada achado tambem aparece no indice com resumo e impacto e em documento
tematico da area, com uma unica capsula navegavel de contexto, impacto, fontes e resolucao. O manifesto continua
canonico para maquina, mas deixa de ser o unico lugar com os detalhes decisivos.

Quando a referencia da skill nao existir, a execucao adiciona um bloco
gerenciado ao arquivo de instrucoes existente ou cria um `AGENTS.md` minimo. Em
mudancas estruturais, esse bloco recebe a nova revisao e data.

## Principios

- Codigo, testes e contratos executaveis prevalecem sobre documentacao antiga.
- Fatos, inferencias e documentacao nao confirmada ficam distintos de achados.
- Lacunas exigem uma obrigacao explicita; divergencias documentais e limitacoes
  de analise recebem classificacoes proprias.
- Caminhos e simbolos tornam cada informacao rastreavel.
- Links relativos tornam documentos relacionados diretamente navegaveis.
- Leitura dirigida por secao evita carregar todo o contexto de uma vez.
- Segredos e dados pessoais nunca entram na documentacao.
