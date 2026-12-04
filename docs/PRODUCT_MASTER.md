# Job Intelligence Platform

## Documento Mestre de Produto, Arquitetura e Implementação

**Versão:** 1.1\
**Data:** 03/12/2026\
**Status:** Baseline de planejamento consolidada, com decisões de
produto de 03/12/2026 (fluxo em duas fases, plano congelado, estados de
gap e proveniência) --- pronta para detalhamento técnico e início da
Foundation\
**Arquitetura:** Modular Monolith com processamento assíncrono
distribuído\
**Stack de referência:** .NET 10 / C# / React / TypeScript / PostgreSQL

------------------------------------------------------------------------

## 1. Objetivo deste documento

Este documento consolida o escopo, as decisões arquiteturais, os fluxos
de negócio, os requisitos não funcionais, os módulos, a estratégia de
processamento, os dados, a segurança, a documentação e o roadmap da Job
Intelligence Platform.

Ele deve ser a fonte de contexto do projeto para desenvolvimento humano
e uso por agentes de IA, independentemente do histórico de conversas.
Decisões ainda dependentes de validação técnica ou operacional estão
identificadas como **baseline proposta**, sem serem apresentadas como
funcionalidades já implementadas.

### 1.1 Convenções de estado

-   **Definido:** requisito ou direção acordada para o produto.
-   **Baseline proposta:** escolha técnica recomendada para iniciar,
    sujeita à validação na implementação.
-   **Futuro:** capacidade planejada para uma fase posterior.
-   **Não implementado:** ainda não existe código funcional.

------------------------------------------------------------------------

# 2. Visão do produto

A Job Intelligence Platform será uma plataforma de inteligência de
mercado, carreira e desenvolvimento profissional orientada por dados e
IA.

**Proposta de valor central (Definido):** dizer ao profissional o que o
mercado exige para o perfil que ele quer, onde ele está em relação a
isso e como se preparar. Alerta de vagas é uma capacidade complementar,
não o centro do produto.

A plataforma deverá:

1.  Permitir que o profissional defina perfis-alvo (cargo, senioridade,
    região, stack e preferências).
2.  Buscar vagas compatíveis com o perfil-alvo em fontes configuradas.
3.  Consolidar os requisitos do mercado para aquele perfil-alvo.
4.  Receber o currículo do profissional e estruturar seu perfil.
5.  Analisar a aderência do profissional aos requisitos do mercado.
6.  Gerar um plano de preparação para os gaps identificados.
7.  Acompanhar a execução do plano e a evolução das competências.
8.  Opcionalmente, monitorar vagas novas e avaliar a aderência a cada
    vaga, com notificações.
9.  Manter contexto, decisões e documentação para continuidade do
    desenvolvimento com diferentes ferramentas de IA.

## 2.0 Fluxo principal do produto (Definido)

### Fase 1 --- Diagnóstico (sob demanda, núcleo do MVP)

1.  O profissional define um perfil-alvo.
2.  O sistema busca uma amostra representativa de vagas desse perfil.
3.  O sistema extrai e consolida os requisitos do mercado (frequência e
    relevância de cada competência).
4.  O profissional anexa o currículo.
5.  O sistema calcula a **aderência agregada**: perfil profissional ×
    requisitos consolidados do mercado.
6.  O sistema gera um **plano de preparação** para os gaps.

### Fase 2 --- Monitoramento (contínuo e opcional)

7.  O profissional ativa o alerta de vagas para o perfil-alvo.
8.  O sistema coleta vagas novas periodicamente e mantém uma base de
    vagas para o usuário.
9.  Cada vaga nova é comparada ao perfil: **aderência por vaga**.
10. O usuário é notificado das vagas acima de um limiar de aderência.
11. As vagas coletadas também atualizam o retrato do mercado do
    perfil-alvo, permitindo detectar mudanças de demanda ao longo do
    tempo.

A Fase 1 entrega o diferencial do produto e deve ser construída
primeiro. A Fase 2 é evolução.

### Ciclo de evolução

`Plano (congelado) → Progresso (atualizável) → Competência no perfil (com origem) → Estado do gap → Novo plano`

Regras detalhadas nas seções 3.2, 3.3 e 7.5.

O produto começará com execução local na máquina do desenvolvedor, mas
deverá permitir evolução para VPS ou cloud sem reescrever os domínios.

## 2.1 Público e caso inicial de referência

O primeiro perfil de referência é um profissional sênior de
backend/.NET, com experiência em C#, .NET, APIs, microsserviços, AWS,
mensageria, arquitetura distribuída, bancos de dados, performance,
resiliência e observabilidade.

Esse perfil servirá como dado inicial para validar o produto, mas o
modelo deverá ser multiusuário e configurável. O sistema não deverá ser
construído com regras fixas para uma única pessoa.

## 2.2 Regiões de busca

O dashboard deverá permitir selecionar:

-   **Brasil**
-   **Mundo**

A região selecionada altera fontes, abrangência geográfica, localização,
moeda e critérios de elegibilidade. Os critérios técnicos de avaliação
devem permanecer consistentes, com adaptações de contexto comercial e
geográfico.

Para Brasil, considerar oportunidades CLT e PJ. O piso inicial de
referência para filtros brasileiros é R\$ 16.000, configurável por
usuário. Para oportunidades internacionais, preservar a moeda original e
considerar localização elegível, autorização de trabalho, idioma e
restrições do anúncio. Esses critérios deverão ser configuráveis e nunca
presumidos quando não houver informação.

------------------------------------------------------------------------

# 3. Escopo funcional: quatro módulos

## 3.1 Módulo 01 --- Job Intelligence

Responsabilidade: descobrir, coletar, organizar e analisar oportunidades
de emprego.

### Funcionalidades

-   Configuração de buscas por usuário.
-   Seleção Brasil/Mundo.
-   Cadastro e habilitação de fontes.
-   Agendamento de buscas.
-   Coleta de vagas.
-   Normalização de dados.
-   Deduplicação entre execuções e fontes.
-   Registro de observações e histórico de alterações.
-   Extração estruturada de requisitos.
-   Classificação de senioridade.
-   Identificação de modalidade, localização, contratação e remuneração.
-   Matching individual por usuário.
-   Scoring explicável.
-   Dashboard e filtros.
-   Alertas no Slack.
-   Histórico de execuções e falhas.
-   Acompanhamento de candidaturas em fase posterior.

### Perfil técnico inicial de busca

-   Senior .NET Engineer.
-   Senior Backend Engineer.
-   Senior Software Engineer.
-   Variações de títulos compatíveis com backend e desenvolvimento de
    sistemas.
-   Staff e Principal devem ser identificados separadamente; não devem
    ser automaticamente tratados como equivalentes a Senior.

Competências de interesse incluem C#, .NET, ASP.NET Core, APIs, backend,
microsserviços, AWS, Kafka, RabbitMQ, arquitetura distribuída, SQL,
performance, resiliência, observabilidade, testes e system design.

### Fontes

A arquitetura deverá suportar conectores independentes. Fontes
candidatas para a primeira onda incluem APIs ou feeds permitidos de
plataformas como Greenhouse, Lever, Ashby, Remotive, Remote OK e Adzuna,
após validação de disponibilidade, termos, limites e credenciais.

Agregadores serão usados para descoberta; quando possível, a fonte
original da empresa ou ATS será a referência final. Não contornar
CAPTCHA, controles antibot ou termos de uso.

## 3.2 Módulo 02 --- Career Intelligence

Responsabilidade: construir um perfil profissional estruturado a partir
de currículos e validação humana.

### Funcionalidades

-   Upload de PDF e DOCX.
-   Extração e normalização de texto.
-   Identificação de experiências, projetos, resultados e
    responsabilidades.
-   Extração de competências e tecnologias.
-   Registro de evidências associadas a experiências e projetos.
-   Certificações, formação e idiomas.
-   Objetivos profissionais.
-   Versionamento de currículos e perfil.
-   Suporte a versões em português e inglês.
-   Validação humana das informações extraídas.

### Regra essencial de evidência

A ausência de uma tecnologia no currículo não significa que o usuário
não a conheça. O sistema deverá distinguir:

1.  Competência comprovada por evidência.
2.  Competência declarada sem evidência suficiente.
3.  Competência não identificada no material disponível.
4.  Gap confirmado pelo usuário ou por avaliação.

O sistema não deve converter automaticamente "não identificado" em "não
possui".

### Base de verdade e proveniência (Definido)

A base de verdade do perfil é **o que o usuário declarou, com a origem
de cada informação registrada** --- não uma verdade absoluta.

-   O usuário pode declarar competências, níveis e gaps fechados. No
    MVP, a declaração é aceita sem validação por IA: a ferramenta é do
    próprio usuário e não há incentivo para fraude.
-   Toda competência registra **origem** e **data**. Origens previstas:
    -   `Resume` --- extraída do currículo.
    -   `UserDeclaration` --- declarada pelo usuário.
    -   `ProjectEvidence` --- projeto ou artefato com link.
    -   `Assessment` --- avaliação (Futuro).
    -   `LearningPlan` --- registrada a partir da execução de um plano.
-   O plano de preparação **respeita** declarações: gap declarado como
    fechado não volta a ser recomendado.
-   A aderência às vagas **usa** a declaração, mas a **sinaliza**:
    "Kubernetes: declarado, sem evidência no currículo".
-   O sistema sugere, sem bloquear, fechar a distância entre o que foi
    declarado e o que o currículo mostra (ex.: "Você fechou Kubernetes,
    mas isso não aparece no seu currículo. Quer incluir um projeto?").
    Essa distância é um dos principais valores do produto.

## 3.3 Módulo 03 --- Learning Intelligence

Responsabilidade: transformar gaps priorizados em evolução mensurável.

### Funcionalidades

-   Identificação de gaps a partir da demanda das vagas.
-   Análise de frequência e relevância de competências.
-   Priorização por impacto de carreira, demanda e esforço.
-   Roadmap de aprendizagem.
-   Planejamento semanal.
-   Recursos oficiais e confiáveis.
-   Exercícios práticos e desafios de arquitetura.
-   Avaliações e registro de resultados.
-   Evidências de aprendizado.
-   Histórico de progresso.
-   Recalcular aderência após evolução.

Fórmula conceitual inicial:

`Priority = (MarketDemand × Gap × CareerImpact) / LearningEffort`

A fórmula deverá ser normalizada, configurável e validada com dados
reais. Concluir um curso ou abrir um link não deve marcar
automaticamente uma competência como dominada.

### Plano de preparação: conteúdo congelado, execução atualizável (Definido)

-   **Conteúdo congelado:** ao ser gerado, o plano registra um retrato
    do momento --- requisitos do mercado, perfil, gaps, prioridades e
    recomendações. Esse conteúdo não é alterado depois.
-   **Execução atualizável:** o usuário marca itens (cursos, atividades,
    exercícios) como concluídos; o percentual de avanço do plano é
    recalculado.
-   **Uma nova comparação gera um novo plano**, nunca altera o anterior.
-   **Apenas um plano ativo por perfil-alvo**; os anteriores viram
    histórico consultável.
-   O sistema mostra a **diferença entre planos**: gaps fechados, gaps
    novos (por mudança de mercado) e mudanças de prioridade.

### Percentual mede esforço; estado do gap mede competência

Concluir 100% dos itens de um gap **não** fecha o gap automaticamente.
O gap é fechado quando o usuário declara o fechamento ou registra
evidência (projeto, exercício, experiência comprovada em currículo
novo). Ver proveniência na seção 3.2.

Estados do gap:

-   `Open` --- aberto.
-   `InProgress` --- em evolução (há progresso registrado).
-   `Closed` --- fechado por declaração ou evidência, com origem.
-   `Reopened` --- reaberto porque o mercado passou a exigir nível maior
    (ex.: "backend" passou a ser "backend com sistemas distribuídos em
    escala"). O histórico é preservado.

Ao gerar um novo plano, o sistema consulta o histórico de gaps: exclui
os `Closed`, mantém os `InProgress` com prioridade ajustada e inclui os
`Open` e `Reopened`.

### Gatilhos de novo plano

-   **Currículo novo:** gera novo plano.
-   **Mudança relevante de mercado** (detectada pela base da Fase 2):
    sugere ao usuário gerar novo plano; não gera automaticamente.
-   **Progresso registrado:** não gera novo plano; atualiza o perfil e o
    estado dos gaps.

## 3.4 Módulo 04 --- AI Development Context

Responsabilidade: manter contexto técnico e governança do próprio
desenvolvimento.

Artefatos essenciais:

-   `AGENTS.md`
-   `README.md`
-   `PROJECT_CONTEXT.md`
-   `ARCHITECTURE_CONTEXT.md`
-   `DOMAIN_CONTEXT.md`
-   `DEVELOPMENT_STATUS.md`
-   `CHANGELOG.md`
-   `BACKLOG.md`
-   `ROADMAP.md`
-   ADRs (Architecture Decision Records)

Os documentos de contexto do desenvolvimento devem ser separados da base
de conhecimento profissional utilizada pelo motor de IA do produto.

### Regras para agentes de IA

Todo agente deverá:

1.  Ler `AGENTS.md`, `README.md`, `DEVELOPMENT_STATUS.md` e ADRs
    relevantes.
2.  Inspecionar o código antes de propor alterações.
3.  Diferenciar implementado, planejado, proposto e rejeitado.
4.  Não inventar funcionalidades ou resultados de testes.
5.  Criar ADR quando alterar decisão arquitetural relevante.
6.  Atualizar documentação e backlog.
7.  Executar testes aplicáveis.
8.  Não marcar tarefa como concluída sem validação.

------------------------------------------------------------------------

# 4. Arquitetura de software

## 4.1 Decisão: Modular Monolith

**Decisão de baseline:** começar com Modular Monolith, não com quatro
microsserviços.

Os quatro módulos representam domínios funcionais, não necessariamente
quatro aplicações ou deploys independentes.

Benefícios:

-   Menor custo operacional inicial.
-   Transações locais quando apropriado.
-   Debug e desenvolvimento mais simples.
-   Limites de domínio explícitos.
-   Possibilidade de extrair serviços quando houver justificativa
    concreta.

### Regras de modularidade

-   Cada módulo é dono de seu domínio, regras e persistência.
-   Um módulo não consulta diretamente tabelas internas de outro módulo.
-   Integrações ocorrem por contratos públicos, interfaces ou eventos.
-   O Shared Kernel deve permanecer pequeno e conter apenas abstrações
    realmente compartilhadas.
-   Não criar dependências circulares.
-   Não compartilhar entidades de domínio entre módulos como atalho.

### Organização lógica sugerida

Schemas PostgreSQL:

-   `job_intelligence`
-   `career_intelligence`
-   `learning_intelligence`
-   `ai_context`
-   `platform`

A separação física por banco poderá ser avaliada futuramente, mas não é
requisito inicial.

## 4.2 Modularidade de negócio versus modularidade de execução

Uma decisão central: **modularidade de negócio não precisa ser igual à
modularidade de execução**.

Podemos manter os módulos no mesmo repositório e no mesmo modelo
arquitetural, mas executar workloads em processos distintos.

Assim: - A API atende o frontend. - Workers executam tarefas
assíncronas. - Diferentes grupos de workers podem escalar
independentemente. - Um workload pesado não deve monopolizar a
capacidade de todos os outros.

## 4.3 Hosts

Baseline proposta:

-   `Host.Api`: API ASP.NET Core.
-   `Host.Worker`: processo de workers, com handlers por tipo de
    workload.
-   `Frontend/Dashboard`: React + TypeScript.

A separação física entre executáveis poderá começar simples e evoluir.
Não é necessário criar um executável por módulo no MVP.

------------------------------------------------------------------------

# 5. Processamento assíncrono e mensageria

## 5.1 Fluxo geral

O frontend envia comandos à API. A API valida, persiste a solicitação e
agenda o processamento. Operações demoradas não são executadas durante a
requisição HTTP.

Fluxo de alto nível:

`Frontend → API → Persistência/Outbox → Broker → Workers → PostgreSQL → API/Frontend`

## 5.2 Coleta e matching são etapas distintas

A coleta produz um catálogo de vagas normalizado e reutilizável.

O matching compara esse catálogo com o perfil e as preferências de cada
usuário.

**A vaga é compartilhável; o resultado de matching é individual e
privado.**

## 5.3 Fluxo detalhado de coleta

1.  Usuário cria ou atualiza uma configuração de busca.
2.  Frontend envia comando à API.
3.  API valida autenticação, autorização, limites e configuração.
4.  API cria uma execução persistida.
5.  API grava evento na Outbox na mesma transação.
6.  Publicador envia evento ao tópico/fila de coleta.
7.  Collection Worker consome a mensagem.
8.  Orchestrator verifica se existe coleta equivalente em andamento ou
    suficientemente recente.
9.  Se houver coleta reutilizável, associa a execução do usuário ao
    resultado compartilhado.
10. Caso contrário, agenda a coleta necessária por fonte e consulta.
11. Conectores consultam fontes respeitando rate limits e termos.
12. Resultados são normalizados.
13. Vagas são deduplicadas e inseridas ou atualizadas.
14. Observações por fonte e snapshots são persistidos.
15. A conclusão da coleta gera eventos/tarefas de matching para usuários
    interessados.
16. Estado da execução é atualizado e disponibilizado no dashboard.

## 5.4 Fluxo detalhado de matching

O matching tem dois modos (Definido):

-   **Aderência agregada (Fase 1):** perfil profissional × requisitos
    consolidados do mercado para um perfil-alvo. Produz o diagnóstico e
    alimenta o plano de preparação.
-   **Aderência por vaga (Fase 2):** perfil profissional × requisitos de
    uma vaga específica. Alimenta alertas e ranking.

Nos dois modos, cada competência exibe sua origem (seção 3.2),
distinguindo o que foi declarado do que está evidenciado.

Fluxo da aderência por vaga:

1.  Matching Worker recebe tarefa para um usuário e conjunto de vagas.
2.  Carrega perfil profissional, evidências e preferências autorizadas.
3.  Aplica filtros determinísticos de elegibilidade.
4.  Compara requisitos e competências.
5.  Utiliza IA para extração, classificação ou explicação quando
    necessário.
6.  Calcula score determinístico e explicável.
7.  Persiste resultado individual.
8.  Atualiza estado.
9.  Publica evento de conclusão.
10. Notificação pode ser enviada conforme regras e preferências do
    usuário.

## 5.5 Tópicos/eventos propostos

Nomes lógicos iniciais:

-   `job-collection-requested`
-   `job-collection-completed`
-   `job-matching-requested`
-   `job-matching-completed`
-   `job-collection-failed`

A escolha entre tópico e fila depende do broker. O desenho deve
preservar contratos independentes do fornecedor.

## 5.6 Orquestração e estado

Cada execução deve possuir identificador, usuário solicitante,
configuração utilizada, estado, timestamps, tentativas, resultado e
falhas.

Estados sugeridos:

-   Pending
-   Scheduled
-   Running
-   PartiallyCompleted
-   Completed
-   Failed
-   Cancelled

Uma execução de usuário pode depender de uma coleta compartilhada. O
modelo deve distinguir a execução lógica do usuário da execução física
da coleta.

## 5.7 Transactional Outbox

A API não deve depender de uma publicação direta ao broker após gravar
no banco.

Na mesma transação PostgreSQL: - Persiste o comando/execução. - Persiste
o evento na tabela Outbox.

Um publicador independente lê eventos pendentes, publica no broker e
registra a confirmação. A publicação pode ocorrer mais de uma vez;
consumidores devem ser idempotentes.

## 5.8 Idempotência e entrega

Assumir entrega pelo menos uma vez, salvo garantias específicas do
broker. Não depender de "exactly once" como solução geral.

Cada mensagem deverá conter identificador único e chave de idempotência.
Consumidores deverão registrar processamento ou usar operações
condicionais/constraints para evitar efeitos duplicados.

## 5.9 Broker: decisão de implementação

Não foi decidido que Kafka será obrigatório.

Baseline: - Manter abstração de publicação e consumo. - Para MVP local,
avaliar fila persistente baseada em PostgreSQL ou RabbitMQ. - Para cloud
AWS, avaliar SQS. - Kafka só deve ser escolhido quando houver
necessidade real de streaming, retenção/replay, throughput ou
ecossistema de eventos que justifique sua operação.

Quartz.NET é responsável por agendamento, não substitui automaticamente
o broker/fila de distribuição. As duas responsabilidades devem ser
separadas.

------------------------------------------------------------------------

# 6. Shared Job Collection Engine

> **Fase:** Futuro (Fase 2 / escala). A coleta compartilhada só se paga
> quando muitos usuários mantêm alertas ativos com perfis-alvo
> parecidos. No MVP, uma coleta por perfil-alvo é suficiente. O modelo
> de dados deve permitir a evolução, mas o engine não entra no MVP.

## 6.1 Objetivo

Evitar que cada usuário provoque uma coleta externa redundante quando
vários usuários solicitarem dados equivalentes.

Cenário de referência: - 500 usuários. - Uma execução diária por
usuário. - Potencial de 500 solicitações no mesmo período. - Fontes e
critérios parcialmente coincidentes.

A plataforma não deve assumir que 500 solicitações equivalem a 500
coletas físicas.

## 6.2 Chave de equivalência

Uma coleta só pode ser reutilizada quando todos os parâmetros que
alteram o resultado forem equivalentes.

Campos candidatos:

-   Fonte/conector.
-   Consulta ou conjunto de termos.
-   Região.
-   Localização.
-   Janela temporal.
-   Filtros suportados pela fonte.
-   Modalidade e tipo de contratação quando aplicados na coleta.
-   Versão do conector e versão das regras de consulta, se afetarem o
    resultado.

Gerar uma `CollectionFingerprint` determinística a partir da
representação canônica desses parâmetros.

Não compartilhar quando: - Parâmetros forem diferentes. - A janela de
validade tiver expirado. - A fonte exigir consulta individual. - Houver
dados ou credenciais específicos do usuário que alterem a consulta. -
Regras contratuais ou de privacidade impedirem o compartilhamento.

## 6.3 Cache e frescor

O resultado compartilhado terá política de frescor por fonte e tipo de
consulta. Não assumir um TTL universal.

Registrar: - `CollectedAt` - `ExpiresAt` ou política equivalente -
`LastValidatedAt` - `CollectionFingerprint` - Estado da coleta - Fonte e
versão do conector

## 6.4 Separação de dados

A coleta compartilhada não autoriza compartilhar: - Currículos. - Perfis
profissionais. - Preferências privadas. - Scores de aderência. -
Explicações individuais. - Histórico de candidaturas. - Notificações
privadas.

Somente os dados públicos ou licenciados da vaga e seus metadados de
origem podem ser reutilizados conforme as permissões da fonte.

------------------------------------------------------------------------

# 7. Modelo de dados conceitual

O modelo abaixo é uma referência de domínio, não um schema final.

## 7.1 Entidades Job Intelligence

-   `Company`
-   `Job`
-   `JobSource`
-   `JobSourceObservation`
-   `JobSnapshot`
-   `JobRequirement`
-   `JobAnalysis`
-   `JobScore`
-   `JobMatch`
-   `TargetProfile` --- perfil-alvo definido pelo usuário (cargo,
    senioridade, região, stack, preferências).
-   `MarketRequirementSnapshot` --- requisitos consolidados do mercado
    para um perfil-alvo em um momento (competência, frequência,
    relevância, tamanho da amostra, data).
-   `JobSearchConfiguration`
-   `JobSearchExecution`
-   `CollectionRequest`
-   `CollectionExecution`
-   `CollectionSubscription`
-   `JobAlert`
-   `ApplicationTracking`

## 7.2 Identidade e deduplicação de vagas

Ordem de preferência: 1. ID externo estável da fonte. 2. URL canônica.
3. Fingerprint de atributos relevantes, com confiança e possibilidade de
revisão.

Não usar apenas empresa + título como identidade, pois uma empresa pode
publicar vagas distintas com o mesmo título.

Quando a mesma vaga for encontrada em outra fonte, criar uma observação
de origem adicional e associar à entidade Job somente quando a
identidade for suficientemente confiável.

## 7.3 Atualização diária

-   Vaga nova: inserir.
-   Vaga já existente e sem mudança: atualizar `LastSeenAt` e observação
    da fonte.
-   Vaga existente com mudança: atualizar estado atual e registrar
    snapshot/diferença.
-   Vaga em outra fonte: adicionar observação de origem.
-   Vaga ausente em uma coleta: não excluir imediatamente.
-   Vaga encerrada: marcar status somente com evidência confiável ou
    política explícita de expiração.

Preservar histórico útil sem armazenar snapshots redundantes
indefinidamente.

## 7.4 Entidades Career Intelligence

-   `ProfessionalProfile`
-   `Resume`
-   `ResumeVersion`
-   `ProfessionalExperience`
-   `ProjectExperience`
-   `Skill`
-   `SkillClaim` --- competência do usuário com nível, origem
    (`Resume`, `UserDeclaration`, `ProjectEvidence`, `Assessment`,
    `LearningPlan`) e data.
-   `SkillEvidence`
-   `Certification`
-   `Education`
-   `LanguageProficiency`
-   `CareerObjective`

## 7.5 Entidades Learning Intelligence

-   `SkillGap` --- gap por usuário e perfil-alvo, com estado (`Open`,
    `InProgress`, `Closed`, `Reopened`), origem do fechamento e
    histórico de transições.
-   `PreparationPlan` --- plano gerado; conteúdo imutável; referencia o
    `MarketRequirementSnapshot` e a versão do perfil usados; status
    `Active` ou `Archived` (um ativo por perfil-alvo).
-   `PreparationPlanItem` --- item do plano (curso, atividade,
    exercício) ligado a um `SkillGap`; conteúdo imutável.
-   `PlanItemProgress` --- execução atualizável de cada item (status,
    data de conclusão, evidência opcional).
-   `LearningRoadmap`
-   `LearningPath`
-   `LearningGoal`
-   `LearningModule`
-   `LearningResource`
-   `LearningActivity`
-   `Assessment`
-   `AssessmentResult`
-   `LearningEvidence`
-   `SkillProgress`
-   `StudySession`

## 7.6 Entidades de plataforma

-   `User`
-   `NotificationPreference`
-   `OutboxMessage`
-   `ProcessedMessage`
-   `ScheduledTask`
-   `AuditEvent`

O modelo multiusuário, autorização e tenant boundary devem ser definidos
explicitamente antes de expor dados a usuários reais.

------------------------------------------------------------------------

# 8. Matching, scoring e IA

## 8.1 Princípios

-   Score deve ser explicável.
-   Regras determinísticas devem ser aplicadas em código.
-   LLM não deve decidir sozinho filtros obrigatórios nem pontuação
    final.
-   Resultado deve mostrar evidências e motivos.
-   Análises devem ser versionadas para permitir comparação.
-   Prompt, modelo, versão, tokens, latência e custo devem ser
    rastreáveis.

## 8.2 Dimensões de avaliação

Separar: - Compatibilidade técnica. - Senioridade e escopo. -
Compatibilidade profissional/contextual. - Condições comerciais e de
contratação. - Elegibilidade geográfica e de trabalho.

Pesos iniciais são configuráveis e deverão ser calibrados. Uma hipótese
de score técnico é distribuir peso entre .NET/C#, backend/APIs, cloud,
mensageria, arquitetura distribuída, dados/performance,
resiliência/observabilidade/testes e senioridade/impacto. Esses pesos
não devem ser tratados como definitivos antes de avaliação.

## 8.3 Estados de análise

-   Atendido com evidência.
-   Declarado sem evidência suficiente.
-   Não identificado.
-   Gap confirmado.
-   Não aplicável.

Cada estado é exibido junto com a origem da informação (currículo,
declaração, projeto, avaliação, plano).

## 8.4 Segurança de IA

-   Validar saídas estruturadas por schema.
-   Tratar descrição de vaga e documentos como dados não confiáveis.
-   Mitigar prompt injection.
-   Não permitir que texto de uma vaga altere instruções do sistema.
-   Definir timeout, retry e limites de tokens.
-   Monitorar custo por usuário e por execução.
-   Permitir reprocessamento controlado.

------------------------------------------------------------------------

# 9. Dashboard e experiência

Telas previstas para Job Intelligence:

1.  Overview.
2.  Job Explorer.
3.  Job Details.
4.  Match Analysis.
5.  Companies.
6.  Sources.
7.  Search Configuration.
8.  Execution History.
9.  Application Tracker.

O seletor Brasil/Mundo deverá estar acessível na configuração e na
experiência de busca.

O usuário deverá visualizar: - Estado das execuções. - Horário da última
coleta. - Fontes consultadas. - Quantidade de vagas novas/atualizadas. -
Falhas parciais. - Score e justificativa. - Estado do matching. -
Histórico e notificações.

O frontend deverá consultar resultados persistidos; não deverá depender
de conexão aberta durante toda a execução.

------------------------------------------------------------------------

# 10. Slack e notificações

MVP: Slack Incoming Webhook pode atender notificações unidirecionais. Se
futuramente forem necessárias interações, comandos ou seleção dentro do
Slack, avaliar Slack App/Bot.

Notificações deverão: - Respeitar preferências e região. - Ter
deduplicação. - Evitar alertas repetidos para a mesma vaga sem mudança
relevante. - Considerar score mínimo configurável; 80 é uma referência
inicial para alertas de alta aderência. - Registrar envio, falha e
tentativa.

------------------------------------------------------------------------

# 11. Escalabilidade e isolamento de workloads

## 11.1 Cenário de referência

Dimensionar para um cenário hipotético de 500 usuários com uma execução
diária cada, com possibilidade de picos de concorrência. O requisito não
é assumir que 500 execuções ocorrerão sempre exatamente ao mesmo tempo,
mas projetar para rajadas e medir a capacidade.

## 11.2 Isolamento

Aplicar: - Filas separadas por tipo de workload. - Pools independentes
de workers. - Limite global de concorrência. - Limite por usuário. -
Limite por fonte. - Limite por provedor de IA. - Fairness/prioridade
para evitar starvation. - Backpressure quando a fila ou dependência
estiver sobrecarregada. - Cancelamento e timeout. - Retry com backoff e
jitter. - Dead Letter Queue ou mecanismo equivalente.

## 11.3 Escala independente

A API, os Collection Workers e os Matching/AI Workers devem poder
escalar independentemente.

Exemplo meramente ilustrativo: - API: múltiplas instâncias. - Collection
Workers: quantidade dimensionada pela fila e rate limits. - Matching
Workers: quantidade dimensionada por CPU, banco e provedor de IA. -
Career Workers: escala própria para processamento de documentos.

Não fixar números de instâncias sem teste de carga.

## 11.4 Evolução

Fase inicial: Modular Monolith com API e Worker Host separados como
processos.

Crescimento: aumentar réplicas e separar pools por workload.

Escala avançada: extrair módulos como serviços quando houver motivo
mensurável de escala, disponibilidade, deploy, segurança ou autonomia. A
extração deve preservar contratos e propriedade de dados.

------------------------------------------------------------------------

# 12. Fontes, conectores e políticas

Cada fonte deverá implementar contrato independente, por exemplo:

``` csharp
public interface IJobSourceConnector
{
    string SourceName { get; }

    Task<IReadOnlyCollection<RawJob>> CollectAsync(
        JobSearchCriteria criteria,
        CancellationToken cancellationToken);
}
```

O contrato real deverá incluir metadados de paginação, limites, falhas
parciais, origem e observabilidade quando necessário.

Regras: - Validar API, licença, termos e rate limits por fonte. -
Implementar timeout e cancelamento. - Não assumir que todas as fontes
suportam os mesmos filtros. - Armazenar URL e referência original. -
Respeitar robots/termos e controles de acesso aplicáveis. - Não
contornar CAPTCHA ou mecanismos antibot. - Tratar conteúdo externo como
não confiável.

------------------------------------------------------------------------

# 13. Segurança, privacidade e conformidade

Requisitos: - Autenticação e autorização. - Isolamento dos dados por
usuário. - Proteção de documentos e currículos. - Criptografia em
trânsito e repouso conforme ambiente. - Segredos em variáveis de
ambiente/secret manager. - Nunca versionar secrets. - Auditoria de
operações relevantes. - Política de retenção e exclusão. - Minimização
de dados enviados a provedores de IA. - Controle de acesso a logs e
prompts. - Proteção contra prompt injection e conteúdo malicioso. -
Respeito à LGPD e às obrigações aplicáveis.

------------------------------------------------------------------------

# 14. Observabilidade e operação

Instrumentar API, workers, broker e chamadas externas com OpenTelemetry.

Logs estruturados devem incluir: - `CorrelationId` - `ExecutionId` -
`UserId` (identificador interno, sem dados pessoais desnecessários) -
`CollectionId` - `JobId` - `SourceName` - `MessageId`

Métricas: - Throughput por fonte. - Duração da coleta. - Duração do
matching. - Tamanho e idade das filas. - Taxa de falha e retry. -
Consumo de CPU/memória. - Conexões PostgreSQL. - Rate limit de fontes. -
Tokens e custo de IA. - Taxa de deduplicação. - Quantidade de vagas
novas/atualizadas.

Definir alertas para filas envelhecidas, falhas recorrentes, limites
externos e custo anormal.

------------------------------------------------------------------------

# 15. Testes e qualidade

## Backend

-   xUnit para testes unitários.
-   Testcontainers para integração com PostgreSQL e broker escolhido.
-   WebApplicationFactory para API.
-   NetArchTest ou alternativa para regras arquiteturais.

## Frontend

-   Vitest.
-   Testing Library.
-   Playwright para testes end-to-end.

## Cenários críticos

-   Duas solicitações equivalentes compartilham coleta.
-   Solicitações diferentes não compartilham indevidamente.
-   Mensagem duplicada não duplica efeitos.
-   Falha após persistência e antes da publicação é recuperada pela
    Outbox.
-   Worker indisponível não perde execução.
-   Uma fonte lenta não bloqueia todas as demais.
-   Limites por usuário e fonte são respeitados.
-   Matching de usuários diferentes permanece isolado.
-   Alteração de vaga gera snapshot.
-   Vaga ausente em uma coleta não é apagada prematuramente.
-   Falhas parciais são apresentadas corretamente.
-   Cancelamento e retry funcionam.

------------------------------------------------------------------------

# 16. Estrutura do repositório

Estrutura proposta:

``` text
job-intelligence-platform/
├── src/
│   ├── BuildingBlocks/
│   │   ├── SharedKernel/
│   │   ├── Observability/
│   │   └── Messaging/
│   ├── Modules/
│   │   ├── JobIntelligence/
│   │   ├── CareerIntelligence/
│   │   ├── LearningIntelligence/
│   │   └── AIContext/
│   ├── Host/
│   │   ├── Api/
│   │   └── Worker/
│   └── Frontend/
│       └── Dashboard/
├── tests/
│   ├── UnitTests/
│   ├── IntegrationTests/
│   ├── ArchitectureTests/
│   └── EndToEndTests/
├── docs/
│   ├── architecture/
│   │   └── decisions/
│   ├── domain/
│   ├── integrations/
│   ├── development/
│   ├── ai-context/
│   └── roadmap/
├── deploy/
│   └── docker-compose.yml
├── AGENTS.md
├── README.md
├── .env.example
└── .gitignore
```

A estrutura poderá ser ajustada ao criar a solution, preservando limites
e responsabilidades.

------------------------------------------------------------------------

# 17. Roadmap e marcos

> **Revisão 1.1:** roadmap reordenado para seguir o fluxo do produto
> (seção 2.0). Currículo e plano de preparação passam a fazer parte do
> núcleo do MVP (Fase 1). Alertas, Slack e coleta compartilhada passam
> para a Fase 2. A sequência é **baseline proposta**.

## M0 --- Foundation

-   Criar repositório.
-   Criar solution .NET.
-   Criar módulos e hosts.
-   Configurar PostgreSQL e migrations.
-   Criar API e Worker.
-   Criar dashboard base.
-   Configurar Docker Compose.
-   Configurar observabilidade.
-   Configurar CI.
-   Criar documentação e AGENTS.md.
-   Testes arquiteturais.

Critério: API, Worker, banco e dashboard executam localmente; pipeline e
testes básicos passam.

## Fase 1 --- Diagnóstico (MVP)

### M1 --- Perfil-alvo e coleta de amostra

-   Cadastro de `TargetProfile` (cargo, senioridade, região, stack).
-   Contrato de conectores.
-   Primeiras fontes aprovadas.
-   Coleta e normalização de uma amostra de vagas por perfil-alvo.
-   Deduplicação básica (ID externo e URL canônica).
-   Outbox, publicação, idempotência e retries.
-   Persistência e rastreabilidade da execução.

Critério: para um perfil-alvo, uma amostra de vagas é coletada,
deduplicada e persistida de forma rastreável.

### M2 --- Requisitos do mercado

-   Extração estruturada de requisitos por vaga (IA com schema).
-   Classificação de senioridade.
-   Consolidação em `MarketRequirementSnapshot` (frequência e relevância
    por competência, tamanho da amostra).
-   Versionamento da análise; custo e observabilidade de IA.

Critério: o usuário vê "o que o mercado exige" para o perfil-alvo, com
base na amostra coletada.

### M3 --- Currículo e perfil profissional

-   Upload PDF/DOCX.
-   Extração e perfil estruturado.
-   `SkillClaim` com origem (`Resume`, `UserDeclaration`, ...).
-   Declaração e validação humana pelo usuário.
-   Versionamento do perfil.

Critério: perfil estruturado a partir do currículo, editável pelo
usuário, com origem registrada por competência.

### M4 --- Aderência agregada e gaps

-   Cruzamento perfil × `MarketRequirementSnapshot`.
-   Score explicável, exibindo declarado × evidenciado.
-   Criação de `SkillGap` com estados.
-   Priorização dos gaps.
-   Sugestão de fechar a distância entre declaração e currículo.

Critério: o usuário recebe diagnóstico explicável de aderência e lista
priorizada de gaps.

### M5 --- Plano de preparação e progresso

-   Geração de `PreparationPlan` com conteúdo congelado.
-   Itens por gap (cursos, atividades, exercícios).
-   `PlanItemProgress` e percentual de avanço.
-   Transições de estado do gap (`Open` → `InProgress` → `Closed`,
    `Reopened`).
-   Novo plano a partir do histórico de gaps; um plano ativo por
    perfil-alvo.
-   Diferença entre planos.

Critério: o usuário gera um plano, registra progresso, fecha gaps e, ao
gerar novo plano, gaps fechados não são recomendados novamente.

## Fase 2 --- Monitoramento

### M6 --- Alertas de vagas e aderência por vaga

-   Ativação de alerta por perfil-alvo.
-   Coleta periódica e base de vagas por usuário.
-   Aderência por vaga.
-   Snapshots e histórico de alterações de vagas.
-   Job Explorer, detalhes e histórico de execução.
-   Notificações (dashboard e Slack) com limiar configurável.
-   Atualização do retrato do mercado e sugestão de novo plano quando a
    demanda mudar.

### M7 --- Escala

-   Shared Job Collection Engine (seção 6).
-   Isolamento de workloads, limites e fairness.
-   Testes de carga e calibração de concorrência.

### M8 --- AI Governance completa

-   Recuperação contextual.
-   Revisão arquitetural assistida.
-   Validação de documentação.
-   Governança de agentes.
-   Busca contextual na documentação.

### Futuro

-   Avaliações geradas por IA como origem de evidência (`Assessment`).
-   Acompanhamento de candidaturas.

------------------------------------------------------------------------

# 18. Definition of Done

Uma tarefa só pode ser considerada concluída quando aplicável:

1.  Implementação concluída.
2.  Testes de domínio e integração executados.
3.  Critérios de aceite verificados.
4.  Tratamento de erros e logs implementados.
5.  Segurança e autorização revisadas.
6.  Documentação atualizada.
7.  ADR criado ou atualizado quando necessário.
8.  Backlog e status atualizados.
9.  Evidências de execução registradas.
10. Nenhuma funcionalidade marcada como pronta apenas porque o código
    foi gerado.

------------------------------------------------------------------------

# 19. ADRs previstos

Os seguintes temas devem ser formalizados em documentos separados. Todos
começam como **Proposed** até revisão e aceitação explícita.

  ADR    Tema
  ------ ------------------------------------------------
  0001   Estilo arquitetural: Modular Monolith
  0002   Plataforma .NET e versionamento
  0003   PostgreSQL e estratégia de persistência
  0004   Arquitetura de conectores de vagas
  0005   Abstração de provedores de IA
  0006   Matching e scoring explicável
  0007   Notificações Slack
  0008   Estratégia regional Brasil/Mundo
  0009   Integração Career Intelligence
  0010   Background jobs e agendamento
  0011   Segurança e privacidade
  0012   Observabilidade e auditoria
  0013   Arquitetura de conectores
  0014   Normalização e deduplicação
  0015   Extração de requisitos com IA
  0016   Matching e scoring
  0017   Busca regional
  0018   Slack notifications
  0019   Processamento de documentos
  0020   Modelo de perfil profissional
  0021   Evidências de competências
  0022   Armazenamento e privacidade
  0023   Extração estruturada
  0024   Cálculo de gaps
  0025   Algoritmo de priorização
  0026   Geração de roadmap
  0027   Evidências e avaliações de aprendizagem
  0028   Estratégia de contexto
  0029   Governança da documentação
  0030   Diretrizes para agentes de IA
  0031   Validação de documentação no CI
  0032   Recuperação de contexto
  0033   Isolamento de workloads e coleta compartilhada

A lista deverá ser consolidada para remover duplicações entre ADRs de
fundação e ADRs detalhados antes de criar os arquivos definitivos. Não
criar dois ADRs para a mesma decisão sem motivo histórico.

------------------------------------------------------------------------

# 20. Backlog prioritário da Sprint 00

## P0 --- necessário para começar com segurança

-   [ ] Confirmar ambiente local e versões instaladas.
-   [ ] Criar repositório GitHub.
-   [ ] Criar solution .NET e estrutura de módulos.
-   [ ] Criar API Host.
-   [ ] Criar Worker Host.
-   [ ] Criar frontend React/TypeScript.
-   [ ] Configurar PostgreSQL e Docker Compose.
-   [ ] Definir estratégia de migrations e schemas.
-   [ ] Criar contratos iniciais de mensagens.
-   [ ] Definir Outbox e idempotência.
-   [ ] Definir estados de execução.
-   [ ] Definir modelo conceitual de Job, Company e Source Observation.
-   [ ] Definir Collection Orchestrator.
-   [ ] Definir modelo de `TargetProfile` e `MarketRequirementSnapshot`.
-   [ ] Definir modelo de `SkillClaim` com origem e de `SkillGap` com
    estados.
-   [ ] Definir modelo de `PreparationPlan` (conteúdo imutável) e
    `PlanItemProgress` (execução atualizável).
-   [ ] Definir aderência agregada e aderência por vaga.
-   [ ] Definir regras de isolamento por usuário.
-   [ ] Criar AGENTS.md e documentos de contexto.
-   [ ] Configurar testes e CI.

## P1 --- após base funcional

-   [ ] Implementar primeiros conectores.
-   [ ] Implementar coleta e normalização de amostra por perfil-alvo.
-   [ ] Implementar deduplicação.
-   [ ] Implementar extração e consolidação de requisitos do mercado.
-   [ ] Implementar aderência agregada e gaps.
-   [ ] Implementar plano de preparação e progresso.

## P2 --- Fase 2 (Monitoramento)

-   [ ] Definir e implementar Shared Job Collection Engine.
-   [ ] Implementar snapshots de vagas.
-   [ ] Implementar aderência por vaga.
-   [ ] Implementar Slack.
-   [ ] Executar testes de carga.
-   [ ] Calibrar concorrência e políticas de fila.

------------------------------------------------------------------------

# 21. Protocolo de desenvolvimento com IA

No início de cada sessão: 1. Ler `AGENTS.md`. 2. Ler
`DEVELOPMENT_STATUS.md`. 3. Ler `BACKLOG.md` e `ROADMAP.md`. 4. Ler ADRs
relevantes. 5. Inspecionar o código e os testes existentes.

Durante a sessão: - Trabalhar em uma feature por vez. - Explicar
decisões e trade-offs. - Não modificar arquitetura sem avaliar
impactos. - Criar testes junto com a implementação. - Atualizar
documentação.

No encerramento: - Atualizar status. - Registrar arquivos alterados. -
Registrar testes executados e resultados. - Registrar problemas
conhecidos. - Definir a próxima tarefa. - Gerar resumo de retomada.

------------------------------------------------------------------------

# 22. Estado atual e próximo passo

## Estado atual

**Planejamento consolidado; implementação ainda não iniciada.**

Definido: - Visão do produto. - Quatro módulos funcionais. - Modular
Monolith como arquitetura inicial. - Separação entre API e processamento
assíncrono. - Collection Workers e Matching Workers. - Coleta
compartilhada quando parâmetros forem equivalentes. - Matching
individual por usuário. - Deduplicação e histórico de vagas. - Outbox e
idempotência como requisitos. - Isolamento de concorrência e escala
independente de workloads. - Dashboard e Slack. - Documentação viva e
governança por ADR.

### Decisões de produto de 03/12/2026 (Definido)

1.  **Fluxo em duas fases:** Fase 1 (diagnóstico: perfil-alvo → vagas →
    requisitos do mercado → currículo → aderência → plano) é o núcleo do
    MVP; Fase 2 (alerta opcional, base de vagas por usuário e aderência
    por vaga) é evolução.
2.  **Matching em dois modos:** aderência agregada (Fase 1) e aderência
    por vaga (Fase 2).
3.  **Plano com conteúdo congelado e execução atualizável;** nova
    comparação gera novo plano; um plano ativo por perfil-alvo.
4.  **Estados de gap:** `Open`, `InProgress`, `Closed`, `Reopened`;
    percentual mede esforço, estado do gap mede competência.
5.  **Base de verdade é a declaração do usuário, com origem
    registrada;** sem validação por IA no MVP.
6.  **A aderência separa declarado de evidenciado** e o sistema sugere
    fechar essa distância no currículo.
7.  **Coleta compartilhada passa para a Fase 2 / escala.**

## Questões em aberto

-   Escopo da região Brasil: fontes brasileiras relevantes (ex.: Gupy)
    não têm API pública conhecida; validar cobertura antes de tratar
    Brasil/Mundo como recurso central.
-   Tamanho mínimo da amostra de vagas para um
    `MarketRequirementSnapshot` ser considerado representativo.
-   Critério de "mudança relevante de mercado" que dispara sugestão de
    novo plano.
-   Critério de reabertura de gap.
-   Objetivo do produto (ferramenta pessoal, portfólio ou SaaS) e seu
    impacto no escopo.

## Não implementar sem validar

-   Broker definitivo.
-   Dimensionamento de workers.
-   TTL por fonte.
-   Pesos definitivos do score.
-   Lista final de fontes e permissões.
-   Política final de retenção de dados.
-   SLA e metas de latência.

Esses itens exigem validação técnica, operacional, de custos e/ou de
termos dos provedores.

## Próximo passo recomendado

Começar pela Sprint 00, após confirmar o sistema operacional e as
ferramentas instaladas na máquina. A primeira entrega deverá ser a
estrutura do repositório, solution .NET, hosts API/Worker, dashboard
vazio, PostgreSQL local, documentação inicial e CI. Em seguida, a Fase 1
(M1 a M5).

## Histórico de revisões

  Versão   Data         Alteração
  -------- ------------ ----------------------------------------------
  1.0      03/12/2026   Baseline inicial de planejamento.
  1.1      03/12/2026   Decisões de produto: fluxo em duas fases,
                        aderência agregada × por vaga, plano congelado
                        com progresso, estados de gap, proveniência,
                        roadmap reordenado, coleta compartilhada na
                        Fase 2.

**Regra final:** o documento representa o baseline de planejamento.
Código, testes e operação deverão ser a fonte de verdade sobre o que
está efetivamente implementado.
