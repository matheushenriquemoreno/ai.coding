# ai.coding

## Sobre o projeto

Este é um **projeto pessoal** dedicado à criação, teste e validação de **skills e fluxos de desenvolvimento próprios** para uso com agentes de IA.

O objetivo é desenvolver e manter um conjunto de skills que implementam metodologias de desenvolvimento de software testadas e aprovadas, garantindo qualidade, rastreabilidade e conformidade em cada etapa do ciclo de vida do software.

## Spec-Driven Development (SDD)

A pasta [`Spec-driven-development/`](Spec-driven-development/) contém o fluxo principal deste projeto: um conjunto de **6 skills** que implementam uma metodologia de desenvolvimento orientada por especificações:

| Skill | Responsabilidade |
|-------|------------------|
| `create-prd` | Transforma ideias e necessidades em requisitos claros e verificáveis |
| `create-technical-design` | Define a solução técnica com arquitetura, tecnologias e decisões |
| `create-implementation-plan` | Converte o PRD e design em plano de execução ordenado e verificável |
| `implement` | Executa o plano fase a fase, produzindo código funcional e testado |
| `review` | Avalia independentemente se a entrega atende à especificação |
| `fix-bug` | Investiga e corrige defeitos sem tratar suposição como causa confirmada |

Para entender detalhadamente como as skills funcionam em conjunto, o fluxo completo de desenvolvimento, a rastreabilidade ponta a ponta e as regras de ouro do SDD, consulte o [README do Spec-driven-development](Spec-driven-development/README.md).

## Skills independentes

| Skill | Responsabilidade |
|-------|------------------|
| `document-codebase-for-ai` | Mapeia um codebase existente e gera documentacao versionada de arquitetura, componentes, contratos, regras, integracoes, dados e operacao para onboarding de agentes de IA |

`document-codebase-for-ai` produz um pacote de leitura progressiva em
`docs/ai-context/`, com metadados de criacao, ultima utilizacao, revisao atual e
um `RELEASES.md` que explica cada atualizacao.
