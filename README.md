# Job Intelligence Platform

Diagnóstico de carreira orientado por dados de mercado. O profissional
define o perfil que quer alcançar; a plataforma descobre o que o mercado
exige para esse perfil, compara com o currículo e gera um plano de
preparação para os gaps.

> **Estado:** planejamento e system design. Nenhum código implementado.

## Fluxo do produto

**Fase 1 — Diagnóstico (MVP)**
perfil-alvo → amostra de vagas → requisitos do mercado → currículo →
aderência → plano de preparação → progresso

**Fase 2 — Monitoramento**
alerta por perfil-alvo → vagas novas → aderência por vaga → notificação

## Documentação

| Documento | Conteúdo |
|-----------|----------|
| [Documento Mestre](docs/PRODUCT_MASTER.md) | Produto, escopo, decisões e roadmap |
| [System Design](docs/architecture/system-design.md) | Requisitos, capacidade, arquitetura, fluxos, dados, IA, API |
| [ADRs](docs/architecture/decisions/README.md) | Decisões arquiteturais |
| [Status](docs/development/DEVELOPMENT_STATUS.md) | O que está feito e o próximo passo |
| [AGENTS.md](AGENTS.md) | Regras para agentes de IA |

## Stack de referência

.NET 10 / C# · ASP.NET Core · PostgreSQL · React + TypeScript ·
Docker Compose · OpenTelemetry
