#!/usr/bin/env python3
"""Generate the synthetic, sanitized 100-row sample dataset.

Deterministic: running this script twice produces identical files.
No real company, website, email or phone number is used.
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "src" / "lesiai_data_sample" / "data"
RNG = random.Random(20261228)

INDUSTRIES = [
    ("智能制造", ["工业机器人", "自动化产线", "传感器"]),
    ("消费电子", ["智能穿戴", "音频设备", "配件"]),
    ("纺织服装", ["面料", "成衣", "家纺"]),
    ("跨境电商", ["家居用品", "户外装备", "宠物用品"]),
    ("汽车零部件", ["精密加工", "电子电气", "内饰件"]),
    ("化工", ["精细化工", "新材料", "涂料"]),
    ("新能源", ["储能设备", "光伏配件", "充电设备"]),
    ("生物医药", ["医疗器械耗材", "诊断试剂", "健康用品"]),
    ("软件服务", ["企业软件", "数据服务", "系统集成"]),
    ("物流供应链", ["国际物流", "仓储服务", "报关服务"]),
    ("家居建材", ["陶瓷卫浴", "五金配件", "照明"]),
    ("食品饮料", ["休闲食品", "饮品", "调味品"]),
]

REGIONS = [
    ("广东", "深圳"), ("广东", "东莞"), ("广东", "佛山"), ("广东", "广州"),
    ("浙江", "杭州"), ("浙江", "宁波"), ("江苏", "苏州"), ("江苏", "无锡"),
    ("上海", "上海"), ("北京", "北京"), ("山东", "青岛"), ("福建", "厦门"),
    ("四川", "成都"), ("湖北", "武汉"), ("河南", "郑州"), ("河北", "石家庄"),
    ("湖南", "长沙"), ("安徽", "合肥"), ("天津", "天津"), ("重庆", "重庆"),
]

ENTITY_TYPES = [
    ("exporter_factory", "出口制造企业"),
    ("trading_company", "贸易公司"),
    ("service_provider", "服务商"),
    ("domestic_manufacturer", "内贸制造企业"),
]
TRADE_ROLES = ["manufacturer", "trading_company", "service_provider"]
TRADE_MODES = ["export", "both", "domestic"]
MARKETS = ["North America", "Europe", "Southeast Asia", "Middle East", "Japan", "South America", "Africa", "China"]
TAGS = ["出口", "英文站", "多语言", "询盘表单", "WhatsApp", "内贸", "服务商", "工厂"]


def grade_for(score: int) -> str:
    if score >= 80:
        return "A"
    if score >= 60:
        return "B"
    if score >= 40:
        return "C"
    return "D"


def clamp(n: int, low: int = 0, high: int = 100) -> int:
    return max(low, min(high, n))


def make_row(index: int) -> dict:
    industry, categories = INDUSTRIES[index % len(INDUSTRIES)]
    province, city = REGIONS[(index * 7 + 3) % len(REGIONS)]
    category = categories[(index * 3) % len(categories)]
    entity_type, entity_label = ENTITY_TYPES[index % len(ENTITY_TYPES)]
    ai_score = clamp(38 + RNG.randint(0, 58), 20, 100)
    crawl = clamp(ai_score + RNG.randint(-8, 10))
    extract = clamp(ai_score + RNG.randint(-12, 8))
    cite = clamp(ai_score + RNG.randint(-14, 12))
    trade_role = TRADE_ROLES[index % len(TRADE_ROLES)]
    if entity_type == "service_provider":
        trade_role = "service_provider"
    trade_mode = TRADE_MODES[index % len(TRADE_MODES)]
    if trade_role == "service_provider":
        trade_mode = "both" if index % 2 == 0 else "domestic"
    if entity_type == "domestic_manufacturer":
        trade_mode = "domestic"
    export_score = clamp({"export": 70, "both": 55, "domestic": 18}[trade_mode] + RNG.randint(-10, 20))
    has_english_site = trade_mode != "domestic" and index % 3 != 0
    has_multilang = has_english_site and index % 4 == 0
    has_inquiry_form = index % 2 == 0
    has_whatsapp = has_english_site and index % 5 == 0
    has_contact = index % 6 != 0
    public_email = f"biz-{index + 1:03d}@sample-{index + 1:03d}.example" if has_contact else None
    public_phone = f"+86-000-0000-{index + 1:04d}" if has_contact and index % 3 == 0 else None
    target_markets = ["China"] if trade_mode == "domestic" else [
        MARKETS[(index + offset) % len(MARKETS)] for offset in range(0, 3 if trade_mode == "both" else 2)
    ]
    tags = [industry, category]
    if has_english_site:
        tags.append("英文站")
    if has_multilang:
        tags.append("多语言")
    if has_inquiry_form:
        tags.append("询盘表单")
    if has_whatsapp:
        tags.append("WhatsApp")
    if trade_role == "service_provider":
        tags.append("服务商")
    return {
        "id": f"sample-{index + 1:03d}",
        "sample": True,
        "name": f"示例{industry}（{city}）有限公司 {index + 1:03d}",
        "domain": f"sample-{index + 1:03d}.example",
        "entity_type": entity_type,
        "entity_type_label": entity_label,
        "industry": industry,
        "category": category,
        "province": province,
        "city": city,
        "region": province if province != city else city,
        "tags": tags,
        "ai_score": ai_score,
        "grade": grade_for(ai_score),
        "crawl_score": crawl,
        "extract_score": extract,
        "cite_score": cite,
        "has_llms_txt": index % 4 == 0,
        "has_jsonld": index % 3 != 0,
        "has_faq": index % 5 == 0,
        "has_param_table": index % 7 == 0,
        "trade_role": trade_role,
        "trade_mode": trade_mode,
        "target_markets": target_markets,
        "has_english_site": has_english_site,
        "has_multilang": has_multilang,
        "has_inquiry_form": has_inquiry_form,
        "has_whatsapp": has_whatsapp,
        "export_score": export_score,
        "public_email": public_email,
        "public_phone": public_phone,
        "has_contact": has_contact,
        "source": "lesiai-data-sample",
        "confidence": round(0.6 + (index % 4) * 0.1, 1),
        "collected_at": f"2026-12-{(index % 18) + 1:02d}",
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    rows = [make_row(i) for i in range(100)]
    jsonl_path = DATA_DIR / "sample_entities.jsonl"
    with jsonl_path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    csv_path = DATA_DIR / "sample_entities.csv"
    fieldnames = list(rows[0].keys())
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            flat = {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in row.items()}
            writer.writerow(flat)
    print(f"wrote {len(rows)} rows -> {jsonl_path} and {csv_path}")


if __name__ == "__main__":
    main()
