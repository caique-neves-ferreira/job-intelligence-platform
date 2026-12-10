"""Testes offline do spike: fontes simuladas (httpx.MockTransport) e LLM falso."""
import json
import pathlib
import re
import sys

import httpx
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import spike  # noqa: E402

ROOT = pathlib.Path(spike.__file__).parent

DOTNET_DESC = (
    "We are looking for a Senior Backend Engineer. Requirements: 6+ years with C# and .NET 8, "
    "ASP.NET Core Web API, SQL Server, Azure, Docker and Kubernetes. Experience with Kafka is required. "
    "Nice to have: Terraform and event-driven architecture. Strong communication and fluent English. "
) * 2
JAVA_DESC = "Senior Java engineer with Spring Boot, AWS and PostgreSQL. " * 10


def fake_routes(request: httpx.Request) -> httpx.Response:
    url = str(request.url)
    if "remotive.com" in url:
        return httpx.Response(200, json={"0-legal-notice": "x", "job-count": 2, "jobs": [
            {"id": 1, "url": "https://remotive.com/remote-jobs/software-dev/senior-net-1", "title": "Senior .NET Backend Engineer",
             "company_name": "Acme", "candidate_required_location": "Worldwide", "description": f"<p>{DOTNET_DESC}</p>",
             "publication_date": "2026-12-01T10:00:00"},
            {"id": 2, "url": "https://remotive.com/remote-jobs/software-dev/java-2", "title": "Senior Java Developer",
             "company_name": "Beta", "candidate_required_location": "USA", "description": JAVA_DESC,
             "publication_date": "2026-12-02T10:00:00"},
        ]})
    if "remoteok.com" in url:
        return httpx.Response(200, json=[
            {"legal": "aviso"},
            {"id": "9", "position": "Senior Backend Developer (.NET)", "company": "Gamma", "url": "https://remoteok.com/remote-jobs/9",
             "description": "<div>" + DOTNET_DESC.replace("Kafka", "RabbitMQ") + "</div>", "location": "LATAM", "date": "2026-11-30T00:00:00"},
            # duplicata da vaga da Acme por conteúdo
            {"id": "10", "position": "Senior .NET Backend Engineer", "company": "Acme", "url": "https://remoteok.com/remote-jobs/10",
             "description": f"<p>{DOTNET_DESC}</p>", "location": "Worldwide", "date": "2026-11-29T00:00:00"},
        ])
    if "boards-api.greenhouse.io" in url:
        if "/boards/naoexiste/" in url:
            return httpx.Response(404, json={"status": 404})
        content = "&lt;p&gt;Platform team. " + DOTNET_DESC + "&lt;/p&gt;"
        return httpx.Response(200, json={"jobs": [
            {"id": 77, "title": "Staff Software Engineer, .NET Platform", "absolute_url": "https://boards.greenhouse.io/acme/jobs/77",
             "location": {"name": "Remote"}, "content": content, "updated_at": "2026-11-28T00:00:00"},
            {"id": 78, "title": "Frontend Engineer", "absolute_url": "https://boards.greenhouse.io/acme/jobs/78",
             "location": {"name": "Remote"}, "content": content, "updated_at": "2026-11-28T00:00:00"},
        ]})
    if "api.lever.co" in url:
        return httpx.Response(200, json=[{
            "id": "lv1", "text": "Senior Software Engineer - C#", "hostedUrl": "https://jobs.lever.co/delta/lv1",
            "categories": {"location": "Remote - Brazil"}, "descriptionPlain": "About us.",
            "lists": [{"text": "Requirements", "content": "<li>" + DOTNET_DESC + "</li>"}],
            "additionalPlain": "", "createdAt": 1764500000000, "workplaceType": "remote"}])
    if "api.ashbyhq.com" in url:
        return httpx.Response(200, json={"jobs": [
            {"id": "ab1", "title": "Senior Backend Engineer (.NET)", "jobUrl": "https://jobs.ashbyhq.com/epsilon/ab1",
             "location": "Remote", "isRemote": True, "isListed": True, "descriptionPlain": DOTNET_DESC.replace("Azure", "AWS"),
             "publishedAt": "2026-11-27T00:00:00"}]})
    return httpx.Response(404)


class FakeLLM:
    """Extrai 'requisitos' por palavras-chave, imitando o formato da ferramenta."""

    KEYWORDS = {
        "C#": ("language", 3), ".NET 8": ("framework", 3), "ASP.NET Core Web API": ("framework", 3),
        "SQL Server": ("database", 2), "Azure": ("cloud", 2), "AWS": ("cloud", 2), "Docker": ("devops", 2),
        "Kubernetes": ("devops", 2), "Kafka": ("messaging", 3), "RabbitMQ": ("messaging", 2),
        "Terraform": ("devops", 2), "event-driven architecture": ("architecture", 3),
        "communication": ("soft_skill", 2), "English": ("soft_skill", 3), "Java": ("language", 3),
        "Spring Boot": ("framework", 3), "PostgreSQL": ("database", 2), "Quantum Widgets": ("other", 2),
    }

    def __init__(self):
        self.calls = 0

    def call_tool(self, model, system, user_text, tool, max_tokens=4000):
        self.calls += 1
        if tool["name"] == "record_resume_skills":
            skills = [{"skill": s, "level": l, "evidence": "Banco X"} for s, l in
                      [("C#", 4), ("ASP.NET Core", 4), ("SQL Server", 3), ("AWS", 3), ("Docker", 3), ("Kafka", 3), ("RabbitMQ", 3)]]
            return spike.LLMResult({"skills": skills}, 3000, 400, model)
        body = user_text.split("<job_posting>")[1]
        reqs = []
        for kw, (cat, level) in self.KEYWORDS.items():
            if re.search(re.escape(kw), body, re.I):
                optional = re.search(r"nice to have:[^.]*" + re.escape(kw), body, re.I)
                reqs.append({"skill": kw, "category": cat, "importance": "preferred" if optional else "required",
                             "level": level, "evidence": kw})
        return spike.LLMResult({"seniority": "senior", "work_mode": "remote", "location_restriction": "Worldwide",
                                "years_experience_min": 6, "requirements": reqs}, 2500, 300, model)


@pytest.fixture()
def workdir(tmp_path, monkeypatch):
    monkeypatch.setattr(spike, "DATA", tmp_path / "data")
    monkeypatch.setattr(spike, "CACHE", tmp_path / "data" / "cache")
    (tmp_path / "data").mkdir()
    return tmp_path


@pytest.fixture()
def cfg():
    c = spike.load_yaml(ROOT / "config.yaml")
    c["sources"]["adzuna"]["enabled"] = False
    c["sources"]["greenhouse"]["boards"] = ["acme", "naoexiste"]
    c["sources"]["lever"]["sites"] = ["delta"]
    c["sources"]["ashby"]["boards"] = ["epsilon"]
    c["sources"]["remotive"]["searches"] = [".net"]
    c["llm"]["price_per_mtok_input"] = 1.0
    c["llm"]["price_per_mtok_output"] = 5.0
    return c


def collect(cfg, monkeypatch):
    monkeypatch.setattr(spike.time, "sleep", lambda *_: None)
    client = httpx.Client(transport=httpx.MockTransport(fake_routes))
    raw, status = spike.collect_all(cfg, client)
    kept, reasons = spike.filter_and_dedup(raw, cfg["target_profile"])
    return raw, status, kept, reasons


def test_strip_html_handles_double_escaped_greenhouse():
    assert spike.strip_html("&lt;p&gt;Hello &amp;amp; bye&lt;/p&gt;") == "Hello & bye"


def test_normalize_term_removes_versions():
    assert spike.normalize_term(".NET 8") == ".net"
    assert spike.normalize_term("Python 3.12") == "python"
    assert spike.normalize_term("C#") == "c#"


def test_catalog_resolves_aliases_and_flags_unknown():
    cat = spike.Catalog.load(ROOT / "skills_catalog.yaml")
    assert cat.resolve("ASP.NET Core Web API") == ("aspnet-core", True)
    assert cat.resolve(".NET 8") == ("dotnet", True)
    assert cat.resolve("k8s") == ("kubernetes", True)
    assert cat.resolve("Kafka development") == ("kafka", True)
    assert cat.resolve("Quantum Widgets") == ("raw:quantum widgets", False)
    assert "aspnet-core" in cat.children["dotnet"]


def test_collect_filters_and_dedups(cfg, monkeypatch):
    raw, status, kept, reasons = collect(cfg, monkeypatch)
    titles = sorted(j.title for j in kept)
    assert "Senior Java Developer" not in titles          # descrição não menciona .NET
    assert "Frontend Engineer" not in titles               # título excluído
    assert len([t for t in titles if t == "Senior .NET Backend Engineer"]) == 1  # duplicata removida
    assert "Senior Software Engineer - C#" in titles       # lever (lists)
    assert "Senior Backend Engineer (.NET)" in titles      # ashby
    assert status["greenhouse[naoexiste]"].startswith("falhou")
    assert reasons["duplicada"] == 1
    assert kept == sorted(kept, key=lambda j: j.published_at, reverse=True)


def test_redact_removes_pii():
    t = spike.redact("Caique Neves — caique@x.com — +55 81 99999-0000 — linkedin.com/in/x — 2015-2019", ["Caique Neves"])
    assert "caique@x.com" not in t and "99999" not in t and "linkedin" not in t and "Caique" not in t
    assert "2015-2019" in t  # datas curtas não são telefone


def test_end_to_end_with_fake_llm(cfg, workdir, monkeypatch):
    raw, status, kept, reasons = collect(cfg, monkeypatch)
    spike.write_json(spike.DATA / "jobs.json", {
        "collected_at": "x", "target_profile": cfg["target_profile"]["name"], "source_status": status,
        "raw_count": len(raw), "discarded": dict(reasons), "jobs": [j.to_dict() for j in kept]})

    llm = FakeLLM()
    spike.cmd_extract(cfg, llm=llm)
    first_calls = llm.calls
    assert first_calls == len(kept)
    spike.cmd_extract(cfg, llm=llm)            # segunda execução: tudo do cache
    assert llm.calls == first_calls

    cv = workdir / "cv.txt"
    cv.write_text("Caique — dev .NET há 15 anos. " * 20 + "email caique@x.com", encoding="utf-8")
    spike.cmd_resume(cfg, str(cv), llm=llm)

    # declara Kubernetes sem evidência e Terraform com evidência
    monkeypatch.setattr(spike, "ROOT", workdir)
    (workdir / "skills_catalog.yaml").write_text((ROOT / "skills_catalog.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    (workdir / "declared.yaml").write_text(
        "skills:\n  - {skill: Kubernetes, level: 2}\n  - {skill: Terraform, level: 2, evidence_url: 'https://github.com/x/y'}\n",
        encoding="utf-8")
    out = spike.cmd_report(cfg)
    report = out.read_text(encoding="utf-8")

    assert "## 2. O que o mercado pede" in report
    assert "| 1 | C# | 100% | 100% |" in report
    m_d = re.search(r"Aderência declarada:\*\* (\d+)%", report)
    m_e = re.search(r"Aderência evidenciada pelo currículo:\*\* (\d+)%", report)
    assert m_d and m_e and int(m_d.group(1)) > int(m_e.group(1))
    sec5 = report.split("## 5.")[1].split("## 6.")[0]
    assert "Kubernetes" in sec5                # declarado sem evidência
    assert "Terraform" not in sec5             # tem evidence_url -> evidenciado
    gaps = report.split("## 4.")[1].split("## 5.")[0]
    assert "Azure" in gaps                     # pedido no mercado e ausente no perfil
    assert "Quantum" not in report             # termo inexistente não aparece do nada
    assert "US$" in report
    assert (spike.DATA / "market.csv").exists()
    # .NET genérico é atendido por inteiro por ASP.NET Core (mais específico) nível 4
    row = next(l for l in report.splitlines() if l.startswith("|") and "| .NET |" in l)
    assert row.endswith("| 4 | 4 |")
    tech = gaps.split("### Comportamentais")[0]
    assert "Inglês" not in tech and "Inglês" in gaps   # idioma fica na tabela própria
    assert ".NET" not in gaps


def test_unresolved_terms_are_reported(cfg, workdir):
    cat = spike.Catalog.load(ROOT / "skills_catalog.yaml")
    ext = {"h1": {"extraction": {"seniority": "senior", "work_mode": "remote", "location_restriction": "x",
                                 "requirements": [{"skill": "Quantum Widgets", "importance": "required", "level": 2},
                                                  {"skill": "C#", "importance": "required", "level": 3},
                                                  {"skill": "csharp", "importance": "preferred", "level": 4}]}}}
    market, unresolved, meta = spike.build_market(ext, cat)
    assert unresolved["quantum widgets"] == 1
    assert market["csharp"].jobs == 1                  # C# e csharp contam uma vez na mesma vaga
    assert market["csharp"].required_ratio == 1.0
    assert market["csharp"].typical_level == 4


def test_hierarchy_specific_satisfies_generic_but_not_reverse():
    cat = spike.Catalog.load(ROOT / "skills_catalog.yaml")
    prof = spike.build_profile({"skills": [{"skill": "Oracle", "level": 3}, {"skill": "SQL", "level": 4}]},
                               [{"skill": "Kafka", "level": 3}], cat)
    assert spike.user_level(prof, cat, "sql", "declared", 0.7) == 4          # próprio
    assert spike.user_level(prof, cat, "messaging", "declared", 0.7) == 3    # Kafka atende Mensageria
    assert spike.user_level(prof, cat, "messaging", "evidenced", 0.7) == 0   # declaração não é evidência
    assert spike.user_level(prof, cat, "sql-server", "declared", 0.7) == pytest.approx(2.8)  # genérico × 0,7
    assert spike.user_level(prof, cat, "azure", "declared", 0.7) == 0        # irmã não atende


# --- structured outputs -----------------------------------------------------------------

def test_strict_schema_adapta_restricoes():
    s = spike.strict_schema(spike.JOB_TOOL["input_schema"])
    assert s["additionalProperties"] is False
    item = s["properties"]["requirements"]["items"]
    assert item["additionalProperties"] is False
    assert "minimum" not in item["properties"]["level"] and "maximum" not in item["properties"]["level"]
    assert "minimum=1" in item["properties"]["level"]["description"]
    assert s["properties"]["years_experience_min"] == {"anyOf": [{"type": "integer"}, {"type": "null"}]}


def test_call_tool_usa_output_config_e_le_json_do_texto():
    import json as _json
    import httpx
    sent = {}

    def handler(request):
        sent.update(_json.loads(request.content))
        return httpx.Response(200, json={
            "model": "claude-haiku-5-5", "stop_reason": "end_turn",
            "content": [{"type": "text", "text": '{"skills": [{"skill": "C#", "level": 4, "evidence": "Banco X"}]}'}],
            "usage": {"input_tokens": 10, "output_tokens": 5},
        })

    client = spike.AnthropicClient("fake")
    client.http = httpx.Client(transport=httpx.MockTransport(handler))
    res = client.call_tool("claude-haiku-5-5", "sys", "texto", spike.RESUME_TOOL)

    assert "tool_choice" not in sent and "tools" not in sent
    assert sent["output_config"]["format"]["type"] == "json_schema"
    assert res.data["skills"][0]["skill"] == "C#"
    assert (res.tokens_in, res.tokens_out) == (10, 5)


def test_call_tool_falha_em_resposta_truncada():
    import httpx
    client = spike.AnthropicClient("fake")
    client.http = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, json={
        "stop_reason": "max_tokens", "content": [{"type": "text", "text": '{"skills": ['}], "usage": {}})))
    with pytest.raises(spike.LLMError, match="max_tokens"):
        client.call_tool("m", "sys", "texto", spike.RESUME_TOOL)
