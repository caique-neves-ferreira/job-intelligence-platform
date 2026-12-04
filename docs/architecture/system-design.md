# System Design — Job Intelligence Platform

**Versão:** 0.1 (rascunho)
**Data:** 03/12/2026
**Base:** [Documento Mestre v1.1](../PRODUCT_MASTER.md)
**Estado:** Nada implementado. Tudo aqui é **baseline proposta**, exceto
o que estiver marcado como **Definido** (decisões de produto já aceitas).

> Convenção: números de capacidade são **hipóteses** para dimensionar o
> desenho, não metas. Devem ser substituídos por medições.

---

## Sumário

1. [Escopo](#1-escopo)
2. [Requisitos funcionais](#2-requisitos-funcionais)
3. [Requisitos não funcionais](#3-requisitos-não-funcionais)
4. [Estimativas de capacidade](#4-estimativas-de-capacidade)
5. [Visão de arquitetura](#5-visão-de-arquitetura)
6. [Módulos e contratos](#6-módulos-e-contratos)
7. [Fluxos principais](#7-fluxos-principais)
8. [Modelo de dados](#8-modelo-de-dados)
9. [Processamento assíncrono](#9-processamento-assíncrono)
10. [Pipeline de IA](#10-pipeline-de-ia)
11. [Aderência e priorização](#11-aderência-e-priorização)
12. [API](#12-api)
13. [Segurança e privacidade](#13-segurança-e-privacidade)
14. [Escala e evolução](#14-escala-e-evolução)
15. [Modos de falha](#15-modos-de-falha)
16. [Trade-offs e alternativas descartadas](#16-trade-offs-e-alternativas-descartadas)
17. [Questões em aberto](#17-questões-em-aberto)

---

## 1. Escopo

O produto responde três perguntas para um profissional:

1. **O que o mercado exige** para o perfil que eu quero?
2. **Onde eu estou** em relação a isso?
3. **Como eu me preparo** para fechar a distância?

| Fase | Conteúdo | Estado |
|------|----------|--------|
| **Fase 1 — Diagnóstico** | Perfil-alvo → amostra de vagas → requisitos do mercado → currículo → aderência agregada → plano de preparação → progresso | Núcleo do MVP (Definido) |
| **Fase 2 — Monitoramento** | Alerta por perfil-alvo → coleta periódica → aderência por vaga → notificação → atualização do retrato do mercado | Evolução (Definido) |
| **Escala** | Coleta compartilhada, isolamento avançado de workloads | Futuro |

Fora de escopo nesta versão: acompanhamento de candidaturas, avaliações
geradas por IA, Slack App interativo, extração de serviços.

---

## 2. Requisitos funcionais

### Fase 1

| ID | Requisito |
|----|-----------|
| RF-01 | O usuário cria, edita e arquiva perfis-alvo (cargo, senioridade, região Brasil/Mundo, stack, modalidade, contratação, remuneração mínima). |
| RF-02 | O sistema coleta uma amostra de vagas compatíveis com o perfil-alvo em fontes habilitadas. |
| RF-03 | O sistema extrai requisitos estruturados de cada vaga e normaliza as competências para um catálogo canônico. |
| RF-04 | O sistema consolida os requisitos em um retrato do mercado (`MarketRequirementSnapshot`): frequência, relevância e nível por competência, com tamanho da amostra. |
| RF-05 | O usuário envia currículo (PDF/DOCX); o sistema extrai experiências e competências como `SkillClaim` com origem `Resume`. |
| RF-06 | O usuário revisa, corrige e declara competências (origem `UserDeclaration`) e anexa evidências (origem `ProjectEvidence`). |
| RF-07 | O sistema calcula a aderência agregada (perfil × retrato do mercado), explicável, separando declarado de evidenciado. |
| RF-08 | O sistema gera gaps priorizados e um plano de preparação com conteúdo congelado. |
| RF-09 | O usuário registra progresso por item do plano; o sistema recalcula o percentual. |
| RF-10 | O usuário fecha gaps por declaração ou evidência; gaps podem ser reabertos. |
| RF-11 | Um novo plano considera o histórico de gaps e mostra a diferença em relação ao anterior; só um plano fica ativo por perfil-alvo. |
| RF-12 | O sistema sugere registrar no currículo competências declaradas sem evidência. |

### Fase 2

| ID | Requisito |
|----|-----------|
| RF-20 | O usuário ativa/desativa alerta por perfil-alvo. |
| RF-21 | O sistema coleta vagas novas periodicamente e mantém a base de vagas do usuário. |
| RF-22 | O sistema calcula aderência por vaga e notifica (dashboard e Slack) acima de um limiar configurável. |
| RF-23 | O sistema detecta mudança relevante no retrato do mercado e sugere novo plano. |
| RF-24 | O sistema registra alterações de vagas (snapshots) e não remove vagas ausentes prematuramente. |

---

## 3. Requisitos não funcionais

| ID | Atributo | Baseline proposta |
|----|----------|-------------------|
| RNF-01 | Responsividade da API | Leituras do dashboard p95 < 300 ms. Nenhuma operação longa dentro da requisição HTTP. |
| RNF-02 | Tempo do diagnóstico | Diagnóstico completo (coleta + extração + aderência) em minutos, não segundos; o usuário acompanha o estado. Meta inicial: < 10 min para amostra de 150 vagas. |
| RNF-03 | Confiabilidade | Nenhuma solicitação aceita é perdida (Outbox). Processamento pelo menos uma vez com consumidores idempotentes. |
| RNF-04 | Explicabilidade | Todo score exibe as competências, pesos, origem e motivo. LLM não decide score nem filtros obrigatórios. |
| RNF-05 | Isolamento | Dados privados (currículo, perfil, aderência, plano) nunca são visíveis a outro usuário. Toda tabela privada tem `user_id` e filtro obrigatório. |
| RNF-06 | Privacidade | Mínimo de dados pessoais enviados a provedores de IA; exclusão completa sob solicitação (LGPD). |
| RNF-07 | Custo de IA | Custo rastreado por execução e por usuário; extração por vaga é cacheada e compartilhada. |
| RNF-08 | Portabilidade | Executa localmente com Docker Compose; migra para VPS/cloud sem reescrever domínios. |
| RNF-09 | Observabilidade | OpenTelemetry em API, workers e chamadas externas; correlação ponta a ponta por `CorrelationId`. |
| RNF-10 | Evolutividade | Limites de módulo verificados por testes arquiteturais. |

---

## 4. Estimativas de capacidade

Hipóteses para dimensionar o desenho no cenário de referência do
Documento Mestre (500 usuários).

| Hipótese | Valor |
|----------|-------|
| Usuários | 500 |
| Perfis-alvo por usuário | 2 → 1.000 perfis-alvo |
| Perfis-alvo **distintos** (muita sobreposição: "Senior .NET remoto") | ~150 |
| Amostra por diagnóstico | 150 vagas |
| Diagnósticos por usuário/mês | 2 |
| Vagas novas/dia (Fase 2, todas as fontes, após deduplicação) | 3.000 |
| Tokens por extração de vaga | ~4.000 entrada + ~600 saída |

### Conclusão mais importante

**O custo de IA escala com vagas distintas, não com usuários.** A vaga e
seus requisitos extraídos são públicos e compartilháveis; o que é
privado é a comparação com o perfil, que é determinística e barata.

| Workload | Volume estimado | Observação |
|----------|-----------------|------------|
| Extração de requisitos (Fase 1) | 1.000 diagnósticos/mês × 150 vagas = 150.000 vagas-diagnóstico, mas com cache por conteúdo cai para a ordem de dezenas de milhares de extrações/mês | Cache por hash de conteúdo é obrigatório |
| Extração de requisitos (Fase 2) | ~3.000/dia ≈ 90.000/mês | ≈ 360 M tokens de entrada/mês: custo relevante → modelo pequeno para extração |
| Aderência por vaga (Fase 2) | 500 usuários × ~60 vagas novas relevantes/dia = 30.000 cálculos/dia | Determinístico, em SQL/memória, milissegundos cada |
| Extração de currículo | ~500 × 2 versões/mês = 1.000/mês | Baixo volume, modelo maior aceitável |
| Armazenamento de vagas | 3.000/dia × ~10 KB ≈ 30 MB/dia ≈ 11 GB/ano (sem compressão, com snapshots enxutos) | PostgreSQL atende confortavelmente |
| Currículos | 500 × 5 versões × ~300 KB ≈ 750 MB | Object storage, não banco |

Implicação de desenho: **um único PostgreSQL + um Worker Host** atende o
MVP e o cenário de 500 usuários com folga. O gargalo real é custo e
rate limit de provedores (IA e fontes), não CPU nem banco.

---

## 5. Visão de arquitetura

### 5.1 Contexto (C4 nível 1)

```mermaid
flowchart LR
    U([Profissional])
    JIP[Job Intelligence Platform]
    SRC[Fontes de vagas<br/>Greenhouse, Lever, Ashby,<br/>Remotive, Adzuna...]
    LLM[Provedor de IA]
    SLK[Slack]

    U -->|define perfil-alvo, envia currículo,<br/>acompanha plano| JIP
    JIP -->|coleta vagas| SRC
    JIP -->|extração estruturada,<br/>explicações| LLM
    JIP -->|alertas Fase 2| SLK
```

### 5.2 Containers (C4 nível 2)

```mermaid
flowchart TB
    U([Profissional])

    subgraph JIP[Job Intelligence Platform]
        WEB[Dashboard<br/>React + TypeScript]
        API[Host.Api<br/>ASP.NET Core]
        WRK[Host.Worker<br/>.NET Worker Service]
        DB[(PostgreSQL<br/>schemas por módulo<br/>+ outbox + fila)]
        OBJ[(Object Storage<br/>currículos)]
    end

    SRC[Fontes de vagas]
    LLM[Provedor de IA]
    SLK[Slack]

    U --> WEB
    WEB -->|HTTPS / JSON| API
    API -->|comandos + outbox<br/>mesma transação| DB
    API -->|upload| OBJ
    WRK -->|consome fila,<br/>persiste resultados| DB
    WRK -->|lê currículo| OBJ
    WRK --> SRC
    WRK --> LLM
    WRK --> SLK
```

| Container | Responsabilidade | Escala |
|-----------|------------------|--------|
| **Dashboard** | UI; consulta resultados persistidos; acompanha estado por polling | CDN/estático |
| **Host.Api** | Autenticação, validação, comandos, leituras; nunca executa trabalho longo | Horizontal, stateless |
| **Host.Worker** | Handlers por tipo de tarefa: coleta, extração, consolidação, aderência, plano, notificação | Horizontal; pools por tipo de tarefa quando necessário |
| **PostgreSQL** | Fonte de verdade; schemas por módulo; Outbox; fila de tarefas | Vertical no MVP; réplica de leitura depois |
| **Object Storage** | Arquivos de currículo (MinIO local, S3 em cloud) | Gerenciado |

### 5.3 Princípio de dados

```mermaid
flowchart LR
    subgraph Compartilhável[Compartilhável entre usuários]
        J[Vaga normalizada]
        R[Requisitos extraídos]
        M[Retrato do mercado<br/>por perfil-alvo canônico]
    end
    subgraph Privado[Privado por usuário]
        P[Perfil e SkillClaims]
        A[Aderência]
        G[Gaps e planos]
        N[Notificações]
    end
    J --> R --> M
    M --> A
    P --> A --> G
    A --> N
```

Tudo à esquerda pode ser reutilizado conforme as permissões da fonte.
Tudo à direita é isolado por `user_id`.

---

## 6. Módulos e contratos

Modular Monolith (ver [ADR-0001](decisions/0001-modular-monolith.md)).
Cada módulo é dono do seu schema; integração por contratos públicos
(interfaces em projeto `*.Contracts`) e eventos.

```mermaid
flowchart LR
    SC[SkillCatalog]
    JI[JobIntelligence]
    CI[CareerIntelligence]
    LI[LearningIntelligence]
    PL[Platform]

    JI -->|normaliza competências| SC
    CI -->|normaliza competências| SC
    LI -->|consulta competências| SC
    JI -->|lê perfil via contrato| CI
    LI -->|consome AdherenceAssessed| JI
    LI -->|registra SkillClaim origem LearningPlan| CI
    JI -.->|notificações| PL
```

| Módulo | Dono de | Expõe (contratos) | Consome |
|--------|---------|-------------------|---------|
| **SkillCatalog** | Catálogo canônico de competências, aliases, hierarquia (ex.: ASP.NET Core ⊂ .NET) | `ISkillResolver` (texto → `SkillId` + confiança) | — |
| **JobIntelligence** | `TargetProfile`, fontes, coleta, `Job`, requisitos extraídos, `MarketRequirementSnapshot`, **cálculo de aderência** (dois modos), alertas | `IMarketSnapshotReader`, evento `AdherenceAssessed` | `ICareerProfileReader`, `ISkillResolver` |
| **CareerIntelligence** | Currículos, versões de perfil, `SkillClaim` com origem, evidências | `ICareerProfileReader`, comando `RegisterSkillClaim` | `ISkillResolver` |
| **LearningIntelligence** | `SkillGap` e estados, `PreparationPlan`, itens, progresso | `IPlanReader` | `AdherenceAssessed`, `IMarketSnapshotReader`, `RegisterSkillClaim` |
| **Platform** | Usuários, preferências de notificação, Outbox, fila, auditoria | `INotificationSender`, `IOutbox`, `ITaskQueue` | — |
| **AIContext** | Contexto de desenvolvimento (documentação) | — | — |

Decisões de fronteira:

- **SkillCatalog é um módulo próprio** ([ADR-0006](decisions/0006-catalogo-canonico-de-competencias.md)).
  Sem um vocabulário comum, "C#", "csharp" e ".NET Core" viram
  competências diferentes e toda comparação vaga × currículo quebra.
- **Aderência vive em JobIntelligence, com um único motor para os dois
  modos** ([ADR-0005](decisions/0005-motor-unico-de-aderencia.md)).
  Learning não recalcula aderência: consome o resultado e gerencia gaps
  e planos.
- **Learning registra evidência em Career via comando**, nunca escreve
  no schema de Career.

---

## 7. Fluxos principais

### 7.1 Diagnóstico de mercado (Fase 1)

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant API as Host.Api
    participant DB as PostgreSQL
    participant W as Host.Worker
    participant S as Fontes
    participant AI as Provedor de IA

    U->>API: POST /target-profiles/{id}/diagnoses
    API->>DB: cria Diagnosis(Pending) + OutboxMessage (1 transação)
    API-->>U: 202 Accepted {diagnosisId}
    DB-->>W: tarefa CollectSample
    W->>S: consulta fontes (rate limit, paginação)
    W->>DB: upsert Job + JobSourceObservation (dedup)
    W->>DB: enfileira ExtractRequirements por vaga sem extração válida
    loop por vaga (paralelo com limite)
        W->>DB: busca extração por ContentHash
        alt já extraída (cache)
            W->>DB: reutiliza
        else nova
            W->>AI: extração estruturada (schema)
            W->>DB: JobRequirementExtraction + custo/tokens
        end
    end
    W->>DB: BuildMarketSnapshot (agregação SQL)
    W->>DB: Diagnosis(MarketReady)
    U->>API: GET /diagnoses/{id} (polling)
    API-->>U: estado + retrato do mercado
```

### 7.2 Currículo e perfil

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant API as Host.Api
    participant OBJ as Object Storage
    participant DB as PostgreSQL
    participant W as Host.Worker
    participant AI as Provedor de IA

    U->>API: POST /resumes (PDF/DOCX)
    API->>OBJ: grava arquivo (chave privada)
    API->>DB: ResumeVersion(Uploaded) + Outbox
    API-->>U: 202 Accepted
    W->>OBJ: lê arquivo
    W->>W: extrai texto + remove PII (nome, e-mail, telefone)
    W->>AI: extração estruturada de experiências e competências
    W->>DB: SkillClaims (origem Resume, PendingReview)
    U->>API: PATCH /profile/skills (confirma, corrige, declara)
    API->>DB: SkillClaims (Confirmed / UserDeclaration)
```

### 7.3 Aderência, gaps e plano

```mermaid
sequenceDiagram
    autonumber
    actor U as Usuário
    participant API as Host.Api
    participant W as Host.Worker
    participant JI as JobIntelligence
    participant CI as CareerIntelligence
    participant LI as LearningIntelligence

    U->>API: POST /diagnoses/{id}/plan
    API-->>U: 202 Accepted
    W->>JI: AssessAdherence(user, snapshot)
    JI->>CI: ICareerProfileReader.Get(user)
    JI->>JI: cálculo determinístico (seção 11)
    JI-->>LI: evento AdherenceAssessed
    LI->>LI: reconcilia SkillGaps com histórico<br/>(Closed excluídos, InProgress mantidos,<br/>Reopened se o nível exigido subiu)
    LI->>LI: prioriza gaps
    LI->>LI: gera PreparationPlan (imutável)<br/>arquiva plano ativo anterior
    LI->>LI: calcula diff com plano anterior
    U->>API: GET /plans/active
```

### 7.4 Progresso e fechamento de gap

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> InProgress: progresso registrado em item do plano
    InProgress --> Closed: declaração ou evidência do usuário
    Open --> Closed: declaração ou evidência do usuário
    Closed --> Reopened: mercado passou a exigir nível maior
    Reopened --> InProgress: progresso registrado
    Reopened --> Closed: declaração ou evidência
```

- Concluir itens atualiza só o percentual (`PlanItemProgress`).
- Fechar um gap gera `RegisterSkillClaim` em Career com a origem
  correspondente (`UserDeclaration`, `ProjectEvidence` ou `LearningPlan`).
- Nenhuma transição apaga histórico (`SkillGapTransition`).

### 7.5 Alerta e aderência por vaga (Fase 2)

```mermaid
sequenceDiagram
    autonumber
    participant SCH as Agendador
    participant W as Host.Worker
    participant DB as PostgreSQL
    participant SLK as Slack

    SCH->>DB: enfileira CollectForAlerts (perfis-alvo com alerta ativo)
    W->>DB: coleta, dedup, extração (cache), igual à Fase 1
    W->>DB: para cada vaga nova × usuário inscrito: AssessJobAdherence
    W->>DB: JobMatch (privado)
    alt score >= limiar e ainda não notificado
        W->>DB: Notification(Pending) + Outbox
        W->>SLK: envio (idempotente por user+job+versão)
    end
    W->>DB: atualiza retrato do mercado incremental
    alt mudança relevante no retrato
        W->>DB: sugestão de novo plano ao usuário
    end
```

---

## 8. Modelo de dados

Modelo lógico; tipos e índices detalhados nas migrations.

### 8.1 job_intelligence

```mermaid
erDiagram
    TARGET_PROFILE ||--o{ DIAGNOSIS : "gera"
    TARGET_PROFILE ||--o| ALERT_SUBSCRIPTION : "tem"
    DIAGNOSIS }o--|| MARKET_REQUIREMENT_SNAPSHOT : "usa"
    MARKET_REQUIREMENT_SNAPSHOT ||--|{ MARKET_SKILL_DEMAND : "contém"
    MARKET_REQUIREMENT_SNAPSHOT }o--o{ JOB : "amostra"
    COMPANY ||--o{ JOB : "publica"
    JOB ||--o{ JOB_SOURCE_OBSERVATION : "observada em"
    JOB ||--o{ JOB_SNAPSHOT : "histórico"
    JOB ||--o{ JOB_REQUIREMENT_EXTRACTION : "versões"
    JOB_REQUIREMENT_EXTRACTION ||--|{ JOB_REQUIREMENT : "contém"
    JOB ||--o{ JOB_MATCH : "avaliada para usuário"
    DIAGNOSIS ||--o| ADHERENCE_ASSESSMENT : "produz"

    TARGET_PROFILE {
        uuid id PK
        uuid user_id
        text title
        text seniority
        text region
        jsonb criteria
        text canonical_key
        text status
    }
    DIAGNOSIS {
        uuid id PK
        uuid user_id
        uuid target_profile_id FK
        uuid snapshot_id FK
        text state
        timestamptz requested_at
        timestamptz completed_at
    }
    MARKET_REQUIREMENT_SNAPSHOT {
        uuid id PK
        text canonical_key
        int sample_size
        timestamptz built_at
        text algorithm_version
    }
    MARKET_SKILL_DEMAND {
        uuid snapshot_id FK
        uuid skill_id
        numeric frequency
        numeric required_ratio
        text typical_level
    }
    JOB {
        uuid id PK
        uuid company_id FK
        text title
        text canonical_url
        text content_hash
        text status
        timestamptz first_seen_at
        timestamptz last_seen_at
    }
    JOB_SOURCE_OBSERVATION {
        uuid id PK
        uuid job_id FK
        text source
        text external_id
        timestamptz observed_at
    }
    JOB_REQUIREMENT_EXTRACTION {
        uuid id PK
        uuid job_id FK
        text content_hash
        text prompt_version
        text model
        int tokens_in
        int tokens_out
        numeric cost
    }
    JOB_REQUIREMENT {
        uuid extraction_id FK
        uuid skill_id
        text importance
        text level
        text evidence_text
    }
    JOB_MATCH {
        uuid id PK
        uuid user_id
        uuid job_id FK
        numeric score
        jsonb explanation
        text algorithm_version
    }
    ADHERENCE_ASSESSMENT {
        uuid id PK
        uuid user_id
        uuid snapshot_id FK
        uuid profile_version_id
        numeric declared_score
        numeric evidenced_score
        jsonb breakdown
        text algorithm_version
    }
```

`canonical_key` do perfil-alvo é a forma normalizada dos critérios que
afetam o mercado (ex.: `senior|backend|dotnet|remote|world`). Perfis-alvo
de usuários diferentes com a mesma chave **reutilizam o mesmo retrato do
mercado** enquanto ele estiver dentro da validade. Isso já é a semente da
coleta compartilhada, sem o engine completo.

### 8.2 career_intelligence

```mermaid
erDiagram
    PROFESSIONAL_PROFILE ||--o{ PROFILE_VERSION : "versões"
    PROFESSIONAL_PROFILE ||--o{ RESUME_VERSION : "currículos"
    PROFESSIONAL_PROFILE ||--o{ SKILL_CLAIM : "competências"
    SKILL_CLAIM ||--o{ SKILL_EVIDENCE : "evidências"
    RESUME_VERSION ||--o{ EXPERIENCE : "extraídas"

    PROFESSIONAL_PROFILE {
        uuid id PK
        uuid user_id
    }
    RESUME_VERSION {
        uuid id PK
        uuid profile_id FK
        text storage_key
        text language
        text state
        timestamptz uploaded_at
    }
    SKILL_CLAIM {
        uuid id PK
        uuid profile_id FK
        uuid skill_id
        text level
        text origin
        text review_state
        timestamptz recorded_at
        uuid source_ref
    }
    SKILL_EVIDENCE {
        uuid id PK
        uuid skill_claim_id FK
        text kind
        text url
        text description
    }
    EXPERIENCE {
        uuid id PK
        uuid resume_version_id FK
        text company
        text role
        date start_date
        date end_date
        text summary
    }
    PROFILE_VERSION {
        uuid id PK
        uuid profile_id FK
        timestamptz created_at
        jsonb claims_digest
    }
```

`SkillClaim.origin` ∈ `Resume`, `UserDeclaration`, `ProjectEvidence`,
`Assessment` (Futuro), `LearningPlan`. Uma competência pode ter várias
claims de origens diferentes; a mais forte define o estado "evidenciado".

### 8.3 learning_intelligence

```mermaid
erDiagram
    SKILL_GAP ||--o{ SKILL_GAP_TRANSITION : "histórico"
    PREPARATION_PLAN ||--|{ PREPARATION_PLAN_ITEM : "itens"
    PREPARATION_PLAN_ITEM ||--o| PLAN_ITEM_PROGRESS : "execução"
    PREPARATION_PLAN_ITEM }o--|| SKILL_GAP : "endereça"
    PREPARATION_PLAN ||--o| PREPARATION_PLAN : "substitui"

    SKILL_GAP {
        uuid id PK
        uuid user_id
        uuid target_profile_id
        uuid skill_id
        text state
        text required_level
        text closed_origin
    }
    SKILL_GAP_TRANSITION {
        uuid gap_id FK
        text from_state
        text to_state
        text reason
        timestamptz at
    }
    PREPARATION_PLAN {
        uuid id PK
        uuid user_id
        uuid target_profile_id
        uuid adherence_assessment_id
        uuid previous_plan_id
        text status
        jsonb diff_from_previous
        timestamptz generated_at
    }
    PREPARATION_PLAN_ITEM {
        uuid id PK
        uuid plan_id FK
        uuid gap_id FK
        int priority
        text kind
        text title
        text resource_url
        int estimated_hours
    }
    PLAN_ITEM_PROGRESS {
        uuid item_id FK
        text status
        timestamptz completed_at
        text evidence_url
    }
```

Imutabilidade do plano: `PREPARATION_PLAN` e `PREPARATION_PLAN_ITEM` só
aceitam `INSERT` (exceto `status` do plano: `Active` → `Archived`).
Garantido no domínio e reforçado por permissão de banco/trigger.
Restrição: índice único parcial `(user_id, target_profile_id) WHERE
status = 'Active'`.

### 8.4 skill_catalog e platform

- `skill_catalog.skill(id, canonical_name, category, parent_id)`
- `skill_catalog.skill_alias(alias_normalized, skill_id)`
- `skill_catalog.unresolved_term(term, occurrences, first_seen_at)`: fila
  de curadoria de termos que o resolvedor não reconheceu.
- `platform.user`, `platform.notification_preference`,
  `platform.outbox_message`, `platform.task_queue`,
  `platform.processed_message`, `platform.audit_event`.

---

## 9. Processamento assíncrono

Baseline proposta em [ADR-0002](decisions/0002-fila-postgresql-e-outbox.md):
**fila em PostgreSQL + Transactional Outbox, sem broker externo no MVP**,
atrás de abstrações `ITaskQueue` / `IOutbox` para permitir troca por
RabbitMQ ou SQS.

### 9.1 Tarefas

| Tarefa | Origem | Idempotência | Concorrência |
|--------|--------|--------------|--------------|
| `CollectSample` | Diagnóstico | `(diagnosis_id)` | Limite por fonte |
| `ExtractRequirements` | Coleta | `(job_id, content_hash, prompt_version)` | Limite por provedor de IA |
| `BuildMarketSnapshot` | Extrações concluídas | `(canonical_key, janela)` | 1 por chave |
| `ExtractResume` | Upload | `(resume_version_id)` | Limite por provedor de IA |
| `AssessAdherence` | Pedido de plano / vaga nova | `(user_id, snapshot_id, profile_version_id)` | CPU |
| `GeneratePlan` | `AdherenceAssessed` | `(adherence_assessment_id)` | Baixa |
| `SendNotification` | Match acima do limiar | `(user_id, job_id, job_version)` | Limite por canal |

### 9.2 Mecânica

```text
Transação de comando:
  INSERT entidade (estado Pending)
  INSERT platform.outbox_message

Relay (no Worker):
  SELECT ... FROM outbox_message WHERE published_at IS NULL
    ORDER BY id LIMIT n FOR UPDATE SKIP LOCKED
  → INSERT platform.task_queue (com idempotency_key única)
  → UPDATE outbox_message SET published_at = now()

Consumidor:
  SELECT ... FROM task_queue
    WHERE state = 'Ready' AND run_after <= now() AND queue = $q
    ORDER BY priority, id LIMIT 1 FOR UPDATE SKIP LOCKED
  → executa handler (efeitos idempotentes)
  → sucesso: state = Done
  → falha: attempts++, run_after = backoff exponencial + jitter
  → attempts > max: state = Dead (DLQ consultável no dashboard)
```

- Tarefas longas renovam um lease (`locked_until`) para que outra instância
  possa recuperá-las se o worker morrer.
- Filas lógicas separadas (`collection`, `ai-extraction`, `matching`,
  `notification`) permitem pools e limites independentes.
- Agendamento (Fase 2) apenas **enfileira**; não executa trabalho.
  Quartz.NET ou um `BackgroundService` com cron simples atende.

### 9.3 Estados de execução

`Pending → Scheduled → Running → (Completed | PartiallyCompleted | Failed | Cancelled)`

O diagnóstico agrega estados das tarefas filhas. Exemplo: 2 de 5 fontes
falharam → `PartiallyCompleted`, com o retrato do mercado gerado a partir
da amostra obtida e o tamanho da amostra exibido.

---

## 10. Pipeline de IA

Baseline em [ADR-0007](decisions/0007-extracao-por-ia-com-cache.md).

| Etapa | Uso de IA | Regra |
|-------|-----------|-------|
| Extração de requisitos da vaga | Sim (modelo pequeno) | Saída JSON validada por schema; competências passam pelo `ISkillResolver` |
| Extração de currículo | Sim (modelo maior) | PII removida antes do envio; usuário revisa o resultado |
| Classificação de senioridade | Sim, com regras de apoio | Regra determinística prevalece quando o título é explícito |
| Score de aderência | **Não** | Código determinístico |
| Filtros de elegibilidade | **Não** | Código determinístico |
| Explicação em linguagem natural | Opcional | Gerada a partir do breakdown já calculado; nunca altera o número |
| Itens do plano (recursos, exercícios) | Sim | Recursos de uma lista curada têm prioridade; links gerados são validados |

Controles obrigatórios:

- **Cache por conteúdo:** chave `(content_hash, prompt_version, model)`.
  Mudou o prompt, gera nova versão; extrações antigas ficam para comparação.
- **Prompt injection:** texto de vaga e currículo entram como dados
  delimitados; instrução do sistema não é concatenada com conteúdo
  externo; saída que não valida no schema é descartada e reprocessada
  uma vez.
- **Rastreabilidade:** modelo, versão de prompt, tokens, latência e custo
  por chamada, agregáveis por usuário e por execução.
- **Abstração de provedor:** `IAiProvider` permite trocar de fornecedor e
  usar modelos diferentes por tarefa.
- **Orçamento:** limite de custo diário global e por usuário; ao atingir,
  tarefas de IA vão para `run_after` no dia seguinte.

---

## 11. Aderência e priorização

Baseline em [ADR-0005](decisions/0005-motor-unico-de-aderencia.md).
Fórmulas iniciais, **a calibrar com dados reais**.

### 11.1 Peso de cada competência no mercado

Para um retrato do mercado com amostra de *N* vagas:

```text
freq(s)      = vagas que pedem s / N
required(s)  = vagas que marcam s como obrigatória / vagas que pedem s
weight(s)    = freq(s) × (0,5 + 0,5 × required(s))
```

Competências com `freq < 5%` são ignoradas no score e listadas como
"menções raras".

### 11.2 Atendimento por competência

```text
level_fit(s) = min(1, nível_usuário(s) / nível_típico_exigido(s))
```

Calculado **duas vezes**:

- **declarado:** considera todas as claims (inclui `UserDeclaration`);
- **evidenciado:** considera só claims com origem `Resume`,
  `ProjectEvidence` ou `Assessment`.

Hierarquia do catálogo:

- a competência **mais específica atende a genérica por inteiro**:
  ASP.NET Core nível 4 atende ".NET" nível 4; Kafka atende "Mensageria";
- a **genérica atende a específica só parcialmente**: "SQL" atende
  "SQL Server" × fator configurável (0,7 no spike);
- competências irmãs não se atendem (Azure não atende AWS).

### 11.3 Score agregado

```text
aderência_declarada   = Σ weight(s) × level_fit_declarado(s)   / Σ weight(s)
aderência_evidenciada = Σ weight(s) × level_fit_evidenciado(s) / Σ weight(s)
```

O dashboard mostra os dois números. A distância entre eles alimenta a
sugestão "isso não aparece no seu currículo" (RF-12).

Aderência por vaga (Fase 2) usa a mesma função, com `weight` vindo da
importância do requisito na vaga em vez da frequência no mercado, mais
filtros de elegibilidade (região, modalidade, contratação, remuneração)
que podem **zerar** o score com motivo explícito.

### 11.4 Prioridade de gap

Do Documento Mestre, normalizado em [0, 1]:

```text
priority(s) = weight(s) × (1 − level_fit_declarado(s)) × career_impact(s)
              / learning_effort(s)
```

`career_impact` e `learning_effort` começam como valores do catálogo
(editáveis) e podem ser ajustados pelo usuário.

---

## 12. API

REST/JSON, versionada em `/api/v1`. Operações longas retornam
`202 Accepted` com o recurso de acompanhamento.

| Método | Rota | Descrição |
|--------|------|-----------|
| `POST` | `/target-profiles` | Cria perfil-alvo |
| `GET` | `/target-profiles` | Lista perfis-alvo do usuário |
| `POST` | `/target-profiles/{id}/diagnoses` | Inicia diagnóstico (202) |
| `GET` | `/diagnoses/{id}` | Estado, amostra, falhas parciais |
| `GET` | `/diagnoses/{id}/market` | Retrato do mercado |
| `POST` | `/resumes` | Upload de currículo (202) |
| `GET` | `/profile` | Perfil com SkillClaims e origem |
| `PATCH` | `/profile/skills` | Confirma, corrige ou declara competências |
| `POST` | `/profile/skills/{skillId}/evidences` | Anexa evidência |
| `POST` | `/diagnoses/{id}/plans` | Calcula aderência e gera plano (202) |
| `GET` | `/plans/active?targetProfileId=` | Plano ativo |
| `GET` | `/plans/{id}` | Plano (ativo ou histórico) com diff |
| `PATCH` | `/plans/{id}/items/{itemId}/progress` | Atualiza progresso |
| `POST` | `/gaps/{id}/close` | Fecha gap (declaração ou evidência) |
| `PUT` | `/target-profiles/{id}/alert` | Ativa/desativa alerta (Fase 2) |
| `GET` | `/matches?targetProfileId=` | Vagas com aderência (Fase 2) |

Requisitos transversais: `Idempotency-Key` em todos os `POST` que criam
trabalho; paginação por cursor; erros em `application/problem+json`;
autorização por recurso (o `user_id` vem do token, nunca do corpo).

---

## 13. Segurança e privacidade

| Tema | Baseline |
|------|----------|
| Autenticação | OIDC (provedor externo, ex.: Keycloak local / Cognito ou Entra em cloud); API valida JWT |
| Autorização | Todo acesso a dado privado filtra por `user_id` do token; filtro global no EF Core + testes de isolamento |
| Currículos | Object storage privado, chave não adivinhável, sem URL pública; download via API autenticada |
| PII e IA | Remover nome, e-mail, telefone e endereço antes de enviar currículo ao provedor; não enviar dados de outros usuários |
| Segredos | Variáveis de ambiente / secret manager; `.env` fora do Git |
| Logs | Sem conteúdo de currículo nem prompts completos em log comum; prompts em armazenamento de acesso restrito, com retenção curta |
| LGPD | Exportação e exclusão completa por usuário (todos os schemas + object storage + registros de IA) |
| Conteúdo externo | Vagas e currículos são dados não confiáveis; sanitização para exibição (XSS) e para prompts (injection) |
| Fontes | Só APIs/feeds permitidos; sem contornar CAPTCHA, antibot ou termos |

---

## 14. Escala e evolução

| Estágio | Topologia | Gatilho para avançar |
|---------|-----------|----------------------|
| **MVP local** | Docker Compose: Api, Worker, PostgreSQL, MinIO | — |
| **VPS / primeiros usuários** | 1 Api, 1–2 Workers, PostgreSQL gerenciado, S3 | Usuários externos |
| **500 usuários** | Api ×2, Workers por fila (`ai-extraction` separado), réplica de leitura | Idade de fila ou custo de IA acima do aceitável |
| **Além** | Broker externo (SQS/RabbitMQ), coleta compartilhada completa, extração de serviço se houver motivo medido | Throughput de fila em Postgres insuficiente, necessidade de replay, ou deploy independente |

O que **não** muda entre estágios: contratos de módulo, modelo de dados
por schema e abstrações `ITaskQueue`, `IOutbox`, `IAiProvider`,
`IJobSourceConnector`.

---

## 15. Modos de falha

| Falha | Efeito | Mitigação |
|-------|--------|-----------|
| Fonte fora do ar ou com rate limit | Amostra menor | Diagnóstico `PartiallyCompleted`; amostra exibida; retry com backoff |
| Amostra pequena demais | Retrato do mercado sem significância | Tamanho mínimo; abaixo dele, o diagnóstico avisa e não gera plano |
| Provedor de IA indisponível ou lento | Extrações atrasam | Retry com jitter; timeout; fila separada; cache evita reprocessar |
| Saída de IA inválida | Requisitos incorretos | Validação por schema; descarte e 1 reprocesso; depois, `Dead` |
| Termo não reconhecido pelo catálogo | Competência perdida na comparação | `unresolved_term` + curadoria; não é descartado silenciosamente |
| Worker morre no meio de tarefa | Tarefa presa | Lease expira; outra instância retoma; handler idempotente |
| Mensagem duplicada | Efeito duplicado | Chave de idempotência única + `processed_message` |
| Falha entre gravar e publicar | Trabalho perdido | Outbox na mesma transação |
| Custo de IA anormal | Prejuízo | Orçamento global e por usuário; alerta |
| Vaga some de uma coleta | Remoção indevida | Não excluir; marcar encerrada só com evidência ou política de expiração |

---

## 16. Trade-offs e alternativas descartadas

| Decisão | Alternativa | Por que não agora |
|---------|-------------|-------------------|
| Modular Monolith | Microsserviços por módulo | Custo operacional sem ganho mensurável no volume estimado |
| Fila em PostgreSQL | Kafka / RabbitMQ / SQS desde o início | Volume cabe no Postgres; menos infraestrutura; Outbox fica transacional sem coordenação distribuída. Abstração preserva a troca. |
| Polling no dashboard | SignalR / WebSocket | Diagnóstico leva minutos; polling a cada poucos segundos basta. SignalR é melhoria futura. |
| Score determinístico | Score dado pelo LLM | Não reproduzível, não explicável, caro e sujeito a injection |
| Catálogo canônico curado | Comparar texto livre ou embeddings | Embeddings ajudam a **sugerir** aliases, mas a comparação precisa de identificadores estáveis para explicar o score |
| Retrato do mercado por `canonical_key` | Retrato por usuário | Reaproveita trabalho entre usuários com o mesmo alvo; custo escala com alvos distintos |
| Plano imutável | Plano editável | Rastreabilidade e diff entre diagnósticos (decisão de produto) |

---

## 17. Questões em aberto

1. **Cobertura Brasil:** fontes brasileiras relevantes (ex.: Gupy) sem API
   pública conhecida. Validar antes de prometer a região Brasil.
2. **Tamanho mínimo de amostra** para um retrato do mercado ser exibido
   como confiável (hipótese inicial: 50 vagas).
3. **Validade do retrato do mercado** por `canonical_key` (hipótese: 7 dias).
4. **Escala de nível** de competência (ex.: 0–4) e como a IA a infere de
   vagas e currículos.
5. **Curadoria do catálogo:** quem aprova aliases novos no MVP (o próprio
   mantenedor) e quando permitir sugestão automática.
6. **Critério de "mudança relevante" de mercado** e de **reabertura de gap**.
7. **Objetivo do produto** (ferramenta pessoal, portfólio ou SaaS) e seu
   efeito em autenticação, multi-tenant e custo.
8. **Provedor de IA e modelos** por tarefa, com base em custo medido.
