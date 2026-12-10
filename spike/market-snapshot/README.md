# Spike — retrato do mercado

**Descartável.** Serve para responder uma pergunta antes de investir no M0:

> O retrato do mercado gerado a partir de vagas reais é útil a ponto de mudar
> o que eu estudo ou o que eu ponho no currículo?

Não é código de produção: Python, um arquivo, sem banco, sem fila. O produto
será em .NET, seguindo o [system design](../../docs/architecture/system-design.md).
As fórmulas e regras daqui são as mesmas do system design (seção 11), para que
o teste valide a ideia que vai ser construída.

## O que faz

```text
collect  → coleta vagas (Remotive, Remote OK, Adzuna, Greenhouse, Lever, Ashby, manuais),
           filtra pelo perfil-alvo e deduplica                        → data/jobs.json
extract  → extrai requisitos de cada vaga com LLM (com cache)          → data/extractions.json
resume   → extrai competências do currículo com LLM (PII removida)     → data/resume_claims.json
report   → agrega o mercado, cruza com o perfil, gera o relatório      → data/report.md, data/market.csv
all      → tudo em sequência
```

## Como rodar

Requisitos: Python 3.11+ e uma chave da API da Anthropic.

```bash
cd spike/market-snapshot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # preencha ANTHROPIC_API_KEY (e Adzuna, se quiser)

python spike.py all ~/Documentos/curriculo.pdf
```

Depois abra `data/report.md`.

Rodar de novo é barato: extrações ficam em cache por conteúdo da vaga. Para
só reprocessar o relatório (ex.: depois de editar o catálogo ou as
declarações), rode `python spike.py report`, que não gasta IA.

## Ajustes que fazem diferença

| Arquivo | Para quê |
|---------|----------|
| `config.yaml` → `target_profile` | Filtros de título e de stack, senioridade, tamanho da amostra |
| `config.yaml` → `sources` | Ligar e desligar fontes; **colocar slugs de empresas** em Greenhouse, Lever e Ashby |
| `data/manual/*.txt` | Colar vagas que você está vendo (LinkedIn, Gupy). Uma por arquivo, título na primeira linha |
| `data/seed/vagas_seed_30.json` | 30 vagas reais de .NET sênior (links e metadados, sem descrição). `python seed_to_manual.py` baixa cada uma para `data/manual/`; as que não abrirem viram `.pending` para colar à mão |
| `declared.yaml` | Competências que você tem e o currículo não mostra. Com `evidence_url`, contam como evidenciadas |
| `skills_catalog.yaml` | Aliases. O relatório lista os termos não reconhecidos: adicione e rode `report` |

### Sobre as fontes

- **Remotive e Remote OK:** públicas e sem chave, mas com volume baixo e foco
  internacional. Os termos pedem atribuição e poucas chamadas por dia.
- **Adzuna:** chave gratuita, cobre Brasil (`br`), mas devolve a descrição
  **truncada**: os requisitos ficam sub-representados.
- **Greenhouse, Lever e Ashby:** descrição completa e de primeira mão, mas
  exigem saber quais empresas consultar. Os slugs de exemplo não foram
  verificados; troque por empresas do seu interesse.
- **Manual:** o jeito legal de incluir vagas do LinkedIn e da Gupy, que não
  têm API pública.

Nenhuma fonte é raspada: só APIs e feeds públicos.

## Custo

Cada vaga custa uma chamada ao modelo de extração (≈ 3–5 mil tokens de
entrada). O relatório mostra tokens; preencha `price_per_mtok_*` em
`config.yaml` com o preço atual do seu provedor para ver o custo estimado.

## Testes

```bash
python -m pytest -q tests
```

Os testes rodam offline: fontes simuladas com `httpx.MockTransport` e um LLM
falso. Eles validam parsing, filtros, deduplicação, cache, remoção de PII,
hierarquia do catálogo, aderência declarada × evidenciada e o relatório.
**Não** validam a qualidade da extração real, que é justamente o que o spike
existe para medir.

## Privacidade

`data/` não vai para o Git (currículo, vagas, extrações e relatório). O
currículo é enviado à API do provedor de IA depois de remover e-mail,
telefone, URLs e os termos de `resume.redact_terms`.
