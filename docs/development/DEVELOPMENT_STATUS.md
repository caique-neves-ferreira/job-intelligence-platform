# Development Status

**Atualizado em:** 03/12/2026

## Estado atual

Planejamento, system design e **spike de validação** escrito.
**Produto (.NET) não implementado.**

## Feito

- Documento Mestre v1.1 com decisões de produto de 03/12/2026.
- System design v0.1 (`docs/architecture/system-design.md`).
- ADRs 0001–0007 (0003 e 0004 aceitos; demais propostos).
- `AGENTS.md` e `README.md`.
- Spike descartável `spike/market-snapshot/` (Python): coleta, extração por
  LLM com cache, catálogo, currículo, aderência declarada × evidenciada e
  relatório.

## Sessão de 03/12/2026 — spike

- **Arquivos:** `spike/market-snapshot/*`; correção da regra de hierarquia
  de competências em `system-design.md` (11.2) e em ADR-0006.
- **Testes executados:** `python -m pytest -q tests` em
  `spike/market-snapshot` — 8 testes, todos passaram (offline, fontes e LLM
  simulados).
- **Não validado:** coleta real (a rede do ambiente de desenvolvimento
  bloqueia as fontes) e qualidade da extração por LLM real. Isso é o que o
  spike existe para medir, rodando na máquina do mantenedor.

## Decisões pendentes antes do M0

- **Resultado do spike:** o retrato do mercado é útil? (checklist na seção 8
  do relatório gerado).
- Aceitar ou ajustar ADRs propostos (0001, 0002, 0005, 0006, 0007).
- Objetivo do produto: ferramenta pessoal, portfólio ou SaaS.
- Cobertura de fontes para a região Brasil.

## Sessão de 10/12/2026 — revisão automática de PR

- **Arquivos:** `.github/workflows/pr-review.yml` e `docs/pr-standards.md`.
- Cada PR é revisado pelo pr-review-agent (Claude, .NET 10) via reusable
  workflow `pr-review-agent/.github/workflows/review.yml@v1`, contra
  `docs/pr-standards.md`. Severidade por regra; `[High]` falha o check.
- Substitui a primeira versão (PR #2), que chamava a versão OpenAI do agente
  fixada no commit `51344ab` e era pulada sem aviso por falta de
  `OPENAI_API_KEY`.
- **Pré-requisito:** segredo `ANTHROPIC_API_KEY` no repositório.
- **Validação:** o próprio PR desta mudança roda o workflow.
- **Pendente:** ruleset na `main` com o check `review / review` obrigatório
  (repositório público desde 10/12/2026).

## Sessão de 10/12/2026 — spike: structured outputs

- **Problema:** o spike pedia saída estruturada forçando ferramenta
  (`tool_choice`), que a API recusa nos modelos atuais (HTTP 400). Mesmo
  defeito encontrado e corrigido no pr-review-agent. Nenhuma extração real
  teria funcionado.
- **Arquivos:** `spike/market-snapshot/spike.py` (`call_tool` usa
  `output_config.format`; `strict_schema` adapta os schemas) e
  `spike/market-snapshot/tests/test_spike.py` (3 testes novos).
- **Testes executados:** `python -m pytest -q tests` — 11 passaram (API
  simulada). Chamada real ainda não validada.

## Próxima tarefa

Rodar o spike com vagas e currículo reais e registrar a conclusão aqui.
Se positiva: M0 — Foundation.

## Problemas conhecidos

- Slugs de Greenhouse/Lever/Ashby em `config.yaml` são exemplos não
  verificados.
- Adzuna devolve descrições truncadas.
