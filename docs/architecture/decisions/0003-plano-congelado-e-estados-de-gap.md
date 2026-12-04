# ADR-0003: Plano de preparação congelado e estados de gap

**Status:** Accepted (decisão de produto, 03/12/2026)
**Data:** 03/12/2026

## Contexto

O usuário precisa acompanhar a execução do plano e, ao gerar um novo
diagnóstico, não receber recomendação do que já fechou. Ao mesmo tempo,
é preciso rastrear como o diagnóstico evoluiu.

## Decisão

- O conteúdo do plano (gaps, prioridades, itens) é imutável após gerado.
- A execução (`PlanItemProgress`) é atualizável; o percentual mede
  esforço.
- Nova comparação gera novo plano; um plano ativo por perfil-alvo; os
  anteriores ficam como histórico, com diff.
- Gap tem estados `Open`, `InProgress`, `Closed`, `Reopened`, com
  histórico de transições. Concluir itens não fecha gap; fechamento exige
  declaração ou evidência.
- Novo plano exclui `Closed`, mantém `InProgress` com prioridade
  ajustada, inclui `Open` e `Reopened`.
- Gatilhos: currículo novo gera plano; mudança de mercado sugere;
  progresso só atualiza perfil e gaps.

## Consequências

- Imutabilidade reforçada no domínio e no banco (só `INSERT` nos itens).
- Índice único parcial para um plano ativo por perfil-alvo.
- Diff entre planos passa a ser funcionalidade de primeira classe.
