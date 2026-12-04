# ADR-0005: Motor único de aderência em JobIntelligence

**Status:** Proposed
**Data:** 03/12/2026

## Contexto

Há dois modos de aderência: agregada (perfil × mercado) e por vaga
(perfil × vaga). Implementá-los em módulos diferentes duplicaria regras
e produziria scores incoerentes.

## Decisão

- Um único motor determinístico em `JobIntelligence` calcula os dois
  modos; a diferença está na origem dos pesos (frequência no mercado ou
  importância na vaga) e nos filtros de elegibilidade.
- O motor lê o perfil via `ICareerProfileReader` e publica
  `AdherenceAssessed`.
- `LearningIntelligence` consome o resultado para gerenciar gaps e
  planos; não recalcula aderência.
- Toda avaliação registra `algorithm_version` e o breakdown.

## Consequências

- Uma fonte de verdade para o score; calibração em um só lugar.
- `JobIntelligence` depende do contrato de `CareerIntelligence`
  (dependência unidirecional).

## Alternativas consideradas

- Aderência agregada em Learning e por vaga em Job: duplicação.
- Módulo `Matching` separado: possível no futuro se crescer; hoje adiciona
  fronteira sem ganho.
