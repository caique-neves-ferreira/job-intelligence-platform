# PR Standards — Job Intelligence Platform

Regras lidas pelo pr-review-agent em cada PR. Só regras verificáveis olhando
o diff. Fonte: `AGENTS.md` e ADRs. Severidade High falha o check.

## Arquitetura (High)

- Um módulo não referencia entidades, DbContext ou tabelas de outro módulo; só `*.Contracts` ou eventos (ADR-0001).
- Nenhuma operação longa (coleta, extração por IA, matching) dentro de controller ou endpoint HTTP; usar comando + Outbox (ADR-0002).
- Score de aderência e filtros são código determinístico; chamada a LLM só para extrair, classificar ou explicar (ADR-0005, ADR-0007).
- Plano de preparação não é alterado depois de criado; progresso fica em entidade separada (ADR-0003).
- Toda competência do usuário gravada tem origem registrada (ADR-0004).
- Consulta a dado privado sempre filtra pelo `user_id` do token, nunca por id vindo do cliente.
- Nenhum segredo, chave de API ou connection string no código ou em arquivo versionado.

## Código .NET (Medium)

- Controllers e endpoints finos: sem regra de negócio.
- async/await de ponta a ponta: proibido `.Result` e `.Wait()`.
- Métodos públicos assíncronos aceitam `CancellationToken`.
- Sem `Console.WriteLine` em código de produto: usar `ILogger`.
- Consumidores de eventos são idempotentes (checam se a mensagem já foi processada).
- Chamada a LLM com cache e registro de tokens consumidos (ADR-0007).

## Qualidade (Low)

- Funcionalidade nova vem com teste no mesmo PR.
- Métodos com até 50 linhas.
- Código do spike (`spike/`) é descartável: avaliar só segredos e dados pessoais versionados.
