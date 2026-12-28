# -*- coding: utf-8 -*-
"""Command line interface for lesiai-data-sample."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from typing import Any

from . import ALL_FIELDS, DISCLAIMER, FIELD_GROUPS, FULL_DATA_URL, VERSION, filter_rows, load_sample, summarize


def _parse_bool(value: str | None) -> bool | None:
    if value is None:
        return None
    lowered = str(value).strip().lower()
    if lowered in {"1", "true", "yes", "y"}:
        return True
    if lowered in {"0", "false", "no", "n"}:
        return False
    raise argparse.ArgumentTypeError("布尔值请使用 true/false")


def _print_table(rows: list[dict[str, Any]], fields: list[str]) -> None:
    def cell(value: Any) -> str:
        if isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False)
        return str(value if value is not None else "")

    widths = {field: max([len(field)] + [len(cell(row.get(field))) for row in rows]) for field in fields}
    print("  ".join(field.ljust(widths[field]) for field in fields))
    print("  ".join("-" * widths[field] for field in fields))
    for row in rows:
        print("  ".join(cell(row.get(field)).ljust(widths[field]) for field in fields))


def cmd_list(args: argparse.Namespace) -> int:
    rows = filter_rows(
        industry=args.industry,
        region=args.region,
        entity_type=args.entity_type,
        trade_role=args.trade_role,
        target_market=args.target_market,
        min_score=args.min_score,
        max_score=args.max_score,
        has_contact=_parse_bool(args.has_contact),
        has_english_site=_parse_bool(args.has_english_site),
        limit=args.limit,
    )
    if args.format == "jsonl":
        for row in rows:
            print(json.dumps(row, ensure_ascii=False))
    elif args.format == "csv":
        writer = csv.DictWriter(sys.stdout, fieldnames=ALL_FIELDS)
        writer.writeheader()
        for row in rows:
            flat = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in row.items()}
            writer.writerow(flat)
    else:
        fields = ["id", "name", "industry", "region", "entity_type", "trade_role", "ai_score", "grade", "has_contact"]
        _print_table(rows, fields)
        print(f"\n{len(rows)} rows (synthetic sample). Full data: {FULL_DATA_URL}")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    rows = filter_rows(
        industry=args.industry,
        region=args.region,
        entity_type=args.entity_type,
        trade_role=args.trade_role,
        min_score=args.min_score,
        max_score=args.max_score,
        has_contact=_parse_bool(args.has_contact),
    )
    result = summarize(rows)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def cmd_fields(_: argparse.Namespace) -> int:
    print("lesiai-data-sample field groups (E/I/R/S/B)")
    for group, fields in FIELD_GROUPS.items():
        print(f"\n[{group}]")
        for field in fields:
            print(f"  - {field}")
    print(f"\n{DISCLAIMER}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    for row in load_sample():
        if row["id"] == args.id or row["domain"] == args.id:
            print(json.dumps(row, ensure_ascii=False, indent=2))
            return 0
    print(f"not found: {args.id}", file=sys.stderr)
    return 1


def cmd_demo(_: argparse.Namespace) -> int:
    rows = load_sample()
    print(f"lesiai-data-sample {VERSION} · {len(rows)} synthetic rows")
    print(DISCLAIMER)
    print("\n== summary ==")
    print(json.dumps(summarize(rows), ensure_ascii=False, indent=2))
    print("\n== filtered: 广东 · ai_score >= 70 · has_contact ==")
    sample = filter_rows(rows, region="广东", min_score=70, has_contact=True)
    _print_table(sample[:8], ["id", "name", "industry", "city", "entity_type", "ai_score", "grade"])
    print(f"\nmatched: {len(sample)}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="lesiai-data-sample", description="乐思AI 行业数据包脱敏样例（E/I/R/S/B）")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command")

    def add_filters(p: argparse.ArgumentParser) -> None:
        p.add_argument("--industry", help="行业，例如 智能制造 / 跨境电商")
        p.add_argument("--region", help="省份或城市，例如 广东 / 深圳")
        p.add_argument("--entity-type", help="实体类型，例如 exporter_factory / trading_company")
        p.add_argument("--trade-role", help="贸易角色，例如 manufacturer / trading_company / service_provider")
        p.add_argument("--target-market", help="目标市场，例如 Europe / North America")
        p.add_argument("--min-score", type=float, help="AI 得分下限")
        p.add_argument("--max-score", type=float, help="AI 得分上限")
        p.add_argument("--has-contact", help="是否有公开商务联系方式 true/false")

    list_parser = sub.add_parser("list", help="按 E/I/R/S/B 筛选样例数据")
    add_filters(list_parser)
    list_parser.add_argument("--has-english-site", help="是否有英文站 true/false")
    list_parser.add_argument("--limit", type=int, help="最多返回条数")
    list_parser.add_argument("--format", choices=["table", "jsonl", "csv"], default="table")
    list_parser.set_defaults(func=cmd_list)

    stats_parser = sub.add_parser("stats", help="输出样例或筛选子集的统计摘要")
    add_filters(stats_parser)
    stats_parser.set_defaults(func=cmd_stats)

    fields_parser = sub.add_parser("fields", help="列出 E/I/R/S/B 字段口径")
    fields_parser.set_defaults(func=cmd_fields)

    show_parser = sub.add_parser("show", help="查看单条样例（按 id 或 domain）")
    show_parser.add_argument("id", help="例如 sample-001 或 sample-001.example")
    show_parser.set_defaults(func=cmd_show)

    demo_parser = sub.add_parser("demo", help="运行完整演示")
    demo_parser.set_defaults(func=cmd_demo)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        args = parser.parse_args(["demo"])
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
