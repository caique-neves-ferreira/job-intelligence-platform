# ADR-0006: Catálogo canônico de competências

**Status:** Proposed
**Data:** 03/12/2026

## Contexto

Vagas e currículos usam nomes diferentes para a mesma competência
("C#", "csharp", ".NET Core", "dotnet"). Sem identificadores estáveis,
a comparação e a explicação do score não funcionam.

## Decisão

- Módulo `SkillCatalog` com `skill` (nome canônico, categoria, pai),
  `skill_alias` e `unresolved_term`.
- `ISkillResolver` converte texto em `SkillId` com confiança; termos não
  resolvidos vão para curadoria, nunca são descartados em silêncio.
- Hierarquia: a competência específica atende a genérica por inteiro
  (ASP.NET Core atende .NET); a genérica atende a específica só
  parcialmente (SQL atende SQL Server × fator).
- Catálogo inicial semeado com as competências do perfil de referência
  e das primeiras amostras.

## Consequências

- Curadoria manual no início; embeddings podem sugerir aliases depois.
- Jobs, Career e Learning referenciam `skill_id`, não texto.
