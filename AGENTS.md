# AGENTS.md

Regras para qualquer agente de IA (Claude, Codex ou outro) que trabalhe
neste repositório.

## Antes de começar

1. Ler este arquivo, `README.md` e `docs/development/DEVELOPMENT_STATUS.md`.
2. Ler `docs/architecture/system-design.md` e os ADRs relevantes em
   `docs/architecture/decisions/`.
3. Inspecionar o código e os testes existentes antes de propor mudanças.

## Fonte de verdade

- Código, testes e execução são a verdade sobre o que está implementado.
- `docs/PRODUCT_MASTER.md` é o baseline de produto.
- ADR `Accepted` é decisão vigente; `Proposed` é direção a validar.
- Diferenciar sempre: implementado, planejado, proposto e rejeitado.

## Regras de arquitetura

- Modular Monolith (ADR-0001). Módulos: `SkillCatalog`,
  `JobIntelligence`, `CareerIntelligence`, `LearningIntelligence`,
  `Platform`, `AIContext`.
- Um módulo não acessa tabelas nem entidades de outro; usa contratos em
  `*.Contracts` ou eventos.
- Operações longas nunca rodam dentro da requisição HTTP: comando +
  Outbox + tarefa (ADR-0002).
- Consumidores são idempotentes.
- Score e filtros são código determinístico; IA só extrai, classifica e
  explica (ADR-0005, ADR-0007).
- Plano de preparação é imutável após gerado; progresso é separado
  (ADR-0003).
- Toda competência do usuário tem origem registrada (ADR-0004).
- Dado privado sempre filtrado por `user_id` do token.

## Regras de trabalho

- Uma feature por vez; testes junto com a implementação.
- Não inventar funcionalidades, resultados de teste ou métricas.
- Mudança de decisão arquitetural exige ADR novo ou atualizado.
- Não marcar tarefa como concluída sem execução e validação.
- Nunca versionar segredos.
- Não contornar CAPTCHA, antibot ou termos de fontes de vagas.

## Ao encerrar uma sessão

Atualizar `docs/development/DEVELOPMENT_STATUS.md` com: o que mudou,
arquivos alterados, testes executados e resultado, problemas conhecidos
e próxima tarefa.
