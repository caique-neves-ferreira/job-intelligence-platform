# ADR-0002: Fila em PostgreSQL e Transactional Outbox no MVP

**Status:** Proposed
**Data:** 03/12/2026

## Contexto

O Documento Mestre deixa o broker em aberto. O volume estimado (dezenas
de milhares de tarefas/dia) cabe em PostgreSQL, e a Outbox precisa ser
transacional com o comando.

## Decisão

- Outbox em `platform.outbox_message`, gravada na mesma transação do
  comando.
- Fila em `platform.task_queue`, consumida com
  `FOR UPDATE SKIP LOCKED`, com filas lógicas, prioridade, `run_after`,
  lease (`locked_until`), tentativas, backoff com jitter e estado `Dead`.
- Chave de idempotência única por tarefa e registro em
  `platform.processed_message`.
- Abstrações `IOutbox` e `ITaskQueue`; nenhum handler depende do
  mecanismo concreto.
- Agendamento apenas enfileira tarefas.

## Consequências

- Nenhuma infraestrutura extra no MVP; testes de integração só com
  Testcontainers PostgreSQL.
- Throughput limitado pelo banco; medir idade e tamanho das filas.
- Troca futura por RabbitMQ ou SQS exige nova implementação das
  abstrações, não mudança nos handlers.

## Alternativas consideradas

- RabbitMQ: mais um serviço para operar sem necessidade medida.
- Kafka: indicado para streaming/replay, que o produto não exige.
- SQS: bom em AWS, mas prende o ambiente local a emulação.
