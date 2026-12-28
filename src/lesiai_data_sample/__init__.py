# -*- coding: utf-8 -*-
"""lesiai-data-sample: 100-row synthetic China business entity sample with E/I/R/S/B fields.

This package is a sanitized sample for field evaluation and pipeline demos.
It contains no real company, website, email or phone number.
"""
from __future__ import annotations

import json
import statistics
from pathlib import Path
from typing import Any, Iterable

VERSION = "0.1.0"
FULL_DATA_URL = "https://www.lesiai.cn/data/"
DISCLAIMER = (
    "合成脱敏样例，仅用于字段与流程演示；不含真实企业、网址或联系方式。"
    "完整行业数据包与筛选口径见 https://www.lesiai.cn/data/"
)

DATA_DIR = Path(__file__).resolve().parent / "data"
SAMPLE_JSONL = DATA_DIR / "sample_entities.jsonl"
SAMPLE_CSV = DATA_DIR / "sample_entities.csv"

# E / I / R / S / B 五维字段口径
FIELD_GROUPS: dict[str, list[str]] = {
    "E": ["entity_type", "entity_type_label", "name", "domain"],
    "I": ["industry", "category", "tags"],
    "R": ["region", "province", "city"],
    "S": [
        "ai_score",
        "grade",
        "crawl_score",
        "extract_score",
        "cite_score",
        "has_llms_txt",
        "has_jsonld",
        "has_faq",
        "has_param_table",
    ],
    "B": [
        "trade_role",
        "trade_mode",
        "target_markets",
        "has_english_site",
        "has_multilang",
        "has_inquiry_form",
        "has_whatsapp",
        "export_score",
        "public_email",
        "public_phone",
        "has_contact",
    ],
}

ALL_FIELDS = [
    "id",
    "sample",
    *FIELD_GROUPS["E"],
    *FIELD_GROUPS["I"],
    *FIELD_GROUPS["R"],
    *FIELD_GROUPS["S"],
    *FIELD_GROUPS["B"],
    "source",
    "confidence",
    "collected_at",
]


def load_sample(path: str | Path | None = None) -> list[dict[str, Any]]:
    """Load the bundled 100-row JSONL sample as a list of dicts."""
    target = Path(path) if path else SAMPLE_JSONL
    rows: list[dict[str, Any]] = []
    with target.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _contains(value: Any, needle: str | None) -> bool:
    if not needle:
        return True
    return str(needle).lower() in str(value or "").lower()


def filter_rows(
    rows: Iterable[dict[str, Any]] | None = None,
    *,
    industry: str | None = None,
    region: str | None = None,
    entity_type: str | None = None,
    trade_role: str | None = None,
    target_market: str | None = None,
    min_score: float | None = None,
    max_score: float | None = None,
    has_contact: bool | None = None,
    has_english_site: bool | None = None,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Filter sample rows with the same dimensions used by the public package page."""
    source = list(rows) if rows is not None else load_sample()
    out: list[dict[str, Any]] = []
    for row in source:
        if industry and not _contains(row.get("industry"), industry):
            continue
        if region and not (
            _contains(row.get("region"), region)
            or _contains(row.get("province"), region)
            or _contains(row.get("city"), region)
        ):
            continue
        if entity_type and not _contains(row.get("entity_type"), entity_type):
            continue
        if trade_role and not _contains(row.get("trade_role"), trade_role):
            continue
        if target_market:
            markets = row.get("target_markets") or []
            if not any(_contains(market, target_market) for market in markets):
                continue
        score = float(row.get("ai_score") or 0)
        if min_score is not None and score < float(min_score):
            continue
        if max_score is not None and score > float(max_score):
            continue
        if has_contact is not None and bool(row.get("has_contact")) != bool(has_contact):
            continue
        if has_english_site is not None and bool(row.get("has_english_site")) != bool(has_english_site):
            continue
        out.append(row)
        if limit is not None and len(out) >= int(limit):
            break
    return out


def _count_by(rows: Iterable[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key) or "未分类")
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def summarize(rows: Iterable[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Compute simple descriptive statistics for the sample or a filtered subset."""
    data = list(rows) if rows is not None else load_sample()
    scores = [float(row.get("ai_score") or 0) for row in data]
    total = len(data)
    return {
        "sample": True,
        "disclaimer": DISCLAIMER,
        "full_data": FULL_DATA_URL,
        "count": total,
        "mean_score": round(statistics.mean(scores), 1) if scores else None,
        "median_score": round(statistics.median(scores), 1) if scores else None,
        "min_score": min(scores) if scores else None,
        "max_score": max(scores) if scores else None,
        "pass_rate_pct": round(sum(1 for s in scores if s >= 60) / total * 100, 1) if total else None,
        "contact_rate_pct": round(sum(1 for r in data if r.get("has_contact")) / total * 100, 1) if total else None,
        "english_site_rate_pct": round(sum(1 for r in data if r.get("has_english_site")) / total * 100, 1) if total else None,
        "by_industry": _count_by(data, "industry"),
        "by_region": _count_by(data, "region"),
        "by_entity_type": _count_by(data, "entity_type"),
        "by_trade_role": _count_by(data, "trade_role"),
        "by_trade_mode": _count_by(data, "trade_mode"),
        "field_groups": FIELD_GROUPS,
    }


__all__ = [
    "VERSION",
    "FULL_DATA_URL",
    "DISCLAIMER",
    "FIELD_GROUPS",
    "ALL_FIELDS",
    "load_sample",
    "filter_rows",
    "summarize",
]
