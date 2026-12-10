"""Converte data/seed/vagas_seed_30.json em arquivos de data/manual/ para o spike.

Para cada vaga, baixa a página e grava o texto em data/manual/NN-empresa.txt
(primeira linha = título, segunda = Empresa:, como o parse_manual espera).
Se a página não abrir ou vier quase vazia, grava NN-empresa.pending com o
cabeçalho e o link: abra o link, cole a descrição e renomeie para .txt.
O spike só lê .txt e .md, então os .pending ficam de fora até você completar.

Uso: python seed_to_manual.py [--offline]
  --offline  não baixa nada, só gera os .pending para colar à mão.
"""
from __future__ import annotations

import html
import json
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).parent
SEED = HERE / "data" / "seed" / "vagas_seed_30.json"
MANUAL = HERE / "data" / "manual"
MIN_CHARS = 400  # abaixo disso a página provavelmente não trouxe a descrição


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (market-snapshot spike)"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|li|h\d|div)>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def header(v: dict) -> str:
    meta = [f"Empresa: {v['empresa']}", f"URL: {v['url']}", f"Fonte: {v['fonte']}"]
    if v.get("modalidade"):
        meta.append(f"Modalidade: {v['modalidade']}")
    if v.get("regime"):
        meta.append(f"Regime: {v['regime']}")
    return v["titulo"] + "\n" + "\n".join(meta) + "\n\n"


def main() -> None:
    offline = "--offline" in sys.argv
    MANUAL.mkdir(parents=True, exist_ok=True)
    vagas = json.loads(SEED.read_text(encoding="utf-8"))["vagas"]
    ok = pending = 0
    for v in vagas:
        base = MANUAL / f"{v['id']:02d}-{slug(v['empresa'])}"
        if base.with_suffix(".txt").exists():
            ok += 1
            continue  # não sobrescreve o que você já colou
        body = ""
        if not offline:
            try:
                body = fetch_text(v["url"])
            except Exception as exc:  # noqa: BLE001 - spike: qualquer falha vira .pending
                print(f"[{v['id']:02d}] falhou ({exc.__class__.__name__}): {v['url']}")
        if len(body) >= MIN_CHARS:
            base.with_suffix(".txt").write_text(header(v) + body, encoding="utf-8")
            ok += 1
        else:
            base.with_suffix(".pending").write_text(
                header(v) + "COLE AQUI A DESCRIÇÃO COMPLETA DA VAGA e renomeie para .txt\n",
                encoding="utf-8",
            )
            pending += 1
    print(f"{ok} prontas em data/manual/*.txt, {pending} para completar à mão (*.pending)")


if __name__ == "__main__":
    main()
