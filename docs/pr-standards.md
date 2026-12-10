# PR Standards — Job Intelligence Platform

Regras lidas pelo [pr-review-agent](https://github.com/caique-neves-ferreira/pr-review-agent)
em cada pull request. Só regras verificáveis olhando o diff. A severidade entre colchetes define o resultado:
**[High]** reprova o check e bloqueia o merge; **[Medium]** e **[Low]** só comentam.

Fonte das regras: `AGENTS.md` e ADRs em `docs/architecture/decisions/`.
Ao mudar uma regra de arquitetura, atualize o ADR e este arquivo juntos.

## Arquitetura (Modular Monolith — ADR-0001)

- [High] Um módulo não referencia entidades, `DbContext`, repositórios nem o
  projeto `Infrastructure` de outro módulo. Comunicação entre módulos só por
  `*.Contracts` ou eventos. Módulos: `SkillCatalog`, `JobIntelligence`,
  `CareerIntelligence`, `LearningIntelligence`, `Platform`, `AIContext`.
- [High] Um módulo não lê nem escreve tabelas de outro módulo (nem via SQL cru).
- [High] Operação longa (chamada a LLM, coleta de vagas, cálculo de aderência
  em lote) não roda dentro da requisição HTTP: comando + Outbox + tarefa
  (ADR-0002).
- [Medium] Consumidores de eventos/tarefas devem ser idempotentes (chave de
  idempotência ou checagem de estado antes de aplicar o efeito).

## Domínio

- [High] Score de aderência e filtros são código determinístico. A IA só
  extrai, classifica e explica; nunca calcula nem decide o score
  (ADR-0005, ADR-0007).
- [High] Plano de preparação é imutável depois de gerado: nada altera um
  plano existente; progresso fica em estrutura separada (ADR-0003).
- [High] Toda competência do usuário grava a origem (declarada, currículo,
  plano concluído etc.) (ADR-0004).

## Segurança e dados

- [High] Dado privado é sempre filtrado pelo `user_id` vindo do token,
  nunca por id recebido no body, rota ou query.
- [High] Nenhum segredo versionado (chaves de API, connection strings,
  tokens), inclusive em `appsettings*.json`, `config.yaml` e testes.
- [High] Coleta de vagas não contorna CAPTCHA, antibot nem termos de uso
  das fontes.

## Integração com LLM

- [Medium] Chamada a LLM passa pela camada de integração do módulo
  `AIContext`, nunca direto de controller ou handler de outro módulo.
- [Medium] Resultado de extração por IA usa cache e registra os tokens
  consumidos (ADR-0007); não repetir a mesma extração para o mesmo conteúdo.

## .NET

- [Medium] Controllers/endpoints finos, sem regra de negócio.
- [Medium] async/await de ponta a ponta: sem `.Result`, `.Wait()` ou
  `GetAwaiter().GetResult()`.
- [Low] Métodos públicos assíncronos recebem `CancellationToken`.
- [Low] Sem `Console.WriteLine`; usar `ILogger`.
- [Low] Métodos com mais de 50 linhas devem ser quebrados.

## Processo

- [Medium] Código novo de regra de negócio vem com testes no mesmo PR.
- [Medium] Mudança de decisão arquitetural vem com ADR novo ou atualizado.
- [Low] O código em `spike/` é descartável e não deve ser referenciado pelo
  produto .NET. Nele, avaliar só segredos e dados pessoais versionados.
