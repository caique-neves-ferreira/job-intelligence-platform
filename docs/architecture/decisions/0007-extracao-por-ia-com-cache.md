# ADR-0007: Extração estruturada por IA com cache por conteúdo

**Status:** Proposed
**Data:** 03/12/2026

## Contexto

Extração de requisitos é o maior custo variável. Vagas são públicas e se
repetem entre usuários, diagnósticos e fontes.

## Decisão

- IA usada para extração e classificação; nunca para score ou filtros.
- Saída validada por JSON Schema; inválida é reprocessada uma vez e
  depois vai para `Dead`.
- Cache por `(content_hash, prompt_version, model)`; extrações antigas
  preservadas para comparação.
- Rastreio de modelo, prompt, tokens, latência e custo por chamada.
- `IAiProvider` permite modelos diferentes por tarefa.
- Orçamento global e por usuário.
- Conteúdo externo tratado como dado não confiável; PII removida de
  currículos antes do envio.

## Consequências

- Custo escala com vagas distintas, não com usuários.
- Mudança de prompt exige versionamento explícito.
