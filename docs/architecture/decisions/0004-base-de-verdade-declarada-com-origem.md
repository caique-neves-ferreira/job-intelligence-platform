# ADR-0004: Base de verdade declarada pelo usuário, com origem

**Status:** Accepted (decisão de produto, 03/12/2026)
**Data:** 03/12/2026

## Contexto

O sistema precisa saber o que o usuário domina para gerar planos e
calcular aderência. Validar competências por avaliação é caro e não é
necessário no MVP, já que a ferramenta é do próprio usuário.

## Decisão

- A declaração do usuário é aceita como verdade para planos.
- Toda competência é uma `SkillClaim` com `origin` (`Resume`,
  `UserDeclaration`, `ProjectEvidence`, `Assessment`, `LearningPlan`) e
  data.
- A aderência é calculada duas vezes: declarada e evidenciada.
- O sistema sugere registrar no currículo o que foi declarado sem
  evidência.

## Consequências

- O plano respeita a declaração; a aderência não esconde a diferença.
- `Assessment` fica reservado para avaliação futura sem mudar o modelo.
