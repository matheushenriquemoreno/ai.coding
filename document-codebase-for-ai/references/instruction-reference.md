# Referencia gerenciada em AGENTS.md e CLAUDE.md

## Objetivo

O pacote `docs/ai-context/` precisa ser descoberto por agentes antes que eles
alterem arquitetura, contratos, regras, dados ou integracoes. Para isso, a
skill mantem um pequeno bloco em um arquivo de instrucoes do codebase.

## Arquivo escolhido

Procure arquivos na raiz do codebase sem diferenciar maiusculas de minusculas.
Use esta precedencia:

1. `AGENTS.md`;
2. `CLAUDE.md`;
3. `CLOUD.md` como alias legado aceito;
4. se nenhum existir, crie `AGENTS.md`.

Se houver mais de um, atualize apenas o primeiro da lista. Nao crie um segundo
arquivo para substituir um arquivo de instrucoes existente.

## Bloco gerenciado

Use exatamente estes marcadores e preserve tudo fora deles. Os marcadores são
comentários HTML e não aparecem visualmente no Markdown renderizado; o conteúdo
visível do arquivo deve ser mínimo:

```markdown
<!-- document-codebase-for-ai:start -->
## Contexto do codebase para IA

- Leia **obrigatoriamente** o Índice de contexto: [`docs/ai-context/README.md`](docs/ai-context/README.md)
<!-- document-codebase-for-ai:end -->
```

Calcule o caminho do índice relativo ao diretório do arquivo de instruções.
Mantenha o idioma predominante do codebase, mas preserve o título, a palavra
**obrigatoriamente**, o nome `README.md` e os marcadores exatamente. A revisão
e a data continuam registradas no `MANIFEST.json` e em `RELEASES.md`, não no
`AGENTS.md`.

## Regras de atualizacao

- Se o bloco existir, substitua somente seu conteudo entre os marcadores.
- Se existir um `AGENTS.md` legado contendo apenas o titulo e a linha de leitura
  obrigatoria, envolva esse conteudo com os marcadores sem adicionar detalhes.
- Se o arquivo mencionar a skill ou `docs/ai-context/` sem os marcadores,
  preserve a mencao e acrescente um bloco gerenciado uma unica vez.
- Se a referencia estiver ausente, acrescente o bloco ao final do arquivo.
- Se nenhum arquivo existir, crie apenas `AGENTS.md` com o bloco.
- Atualize revisao e data somente quando houver mudanca estrutural; a primeira
  inclusao recebe a revisao atual mesmo sem uma mudanca anterior.
- Nao remova, reorganize ou corrija outras instrucoes do usuario.
- Nao copie segredos, caminhos absolutos ou dados pessoais para o bloco.

## Registro

Inclua em `MANIFEST.json`:

```json
"instruction_references": [
  {
    "path": "AGENTS.md",
    "kind": "AGENTS.md",
    "action": "created|added|updated|unchanged",
    "reference_path": "docs/ai-context/README.md",
    "documentation_version": "1.0.0",
    "last_structural_update": "2026-09-14T10:30:00-03:00"
  }
]
```

Quando o bloco for criado ou atualizado, liste o arquivo afetado em
`RELEASES.md`. Uma execucao sem mudanca estrutural pode registrar `unchanged`
sem criar uma nova release.
