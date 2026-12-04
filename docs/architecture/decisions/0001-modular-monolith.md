# ADR-0001: Modular Monolith com API e Worker separados

**Status:** Proposed
**Data:** 03/12/2026

## Contexto

O produto tem domínios distintos (vagas, carreira, aprendizado) mas um
volume estimado que cabe em um único banco e poucos processos
(ver system design, seção 4). Microsserviços trariam custo operacional
sem ganho mensurável.

## Decisão

- Um repositório, uma solution .NET, módulos `SkillCatalog`,
  `JobIntelligence`, `CareerIntelligence`, `LearningIntelligence`,
  `Platform` e `AIContext`.
- Cada módulo é dono do seu schema PostgreSQL e expõe contratos em um
  projeto `*.Contracts`. Nenhum módulo acessa tabelas de outro.
- Dois hosts executáveis: `Host.Api` (HTTP) e `Host.Worker` (tarefas
  assíncronas). Os dois carregam os mesmos módulos.
- Limites verificados por testes arquiteturais (NetArchTest ou similar).

## Consequências

- Deploy e debug simples; transações locais quando o caso pede.
- Disciplina de fronteira depende de testes arquiteturais no CI.
- Extração futura de serviço é possível sem reescrever domínio.

## Alternativas consideradas

- Microsserviços por módulo: descartado pelo custo operacional.
- Monolito sem módulos: descartado, perde limites de domínio.
