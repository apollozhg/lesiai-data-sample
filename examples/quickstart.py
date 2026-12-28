"""Quickstart for the lesiai-data-sample package (run after `pip install -e .`)."""

from collections import Counter

from lesiai_data_sample import filter_rows, load_sample, summarize

rows = load_sample()
print(f"loaded {len(rows)} synthetic rows")

gd = filter_rows(rows, region="广东", min_score=70, has_contact=True)
print(f"Guangdong, score>=70, has_contact: {len(gd)}")
for row in gd[:5]:
    print(" -", row["id"], row["name"], row["ai_score"], row["entity_type"])

summary = summarize(gd)
print("mean score:", summary["mean_score"], "pass rate:", summary["pass_rate_pct"], "%")
print("industries:", dict(Counter(row["industry"] for row in gd)))
