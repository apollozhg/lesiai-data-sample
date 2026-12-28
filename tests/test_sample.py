import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from lesiai_data_sample import (  # noqa: E402
    ALL_FIELDS,
    FIELD_GROUPS,
    SAMPLE_CSV,
    SAMPLE_JSONL,
    filter_rows,
    load_sample,
    summarize,
)


class SampleDataTests(unittest.TestCase):
    def test_dataset_shape_and_fields(self):
        rows = load_sample()
        self.assertEqual(len(rows), 100)
        self.assertEqual(len({row["id"] for row in rows}), 100)
        for row in rows:
            self.assertTrue(row["sample"])
            self.assertTrue(row["domain"].endswith(".example"))
            self.assertEqual(row["source"], "lesiai-data-sample")
            for group in ("E", "I", "R", "S", "B"):
                for field in FIELD_GROUPS[group]:
                    self.assertIn(field, row, f"{row['id']} missing {field}")
            self.assertGreaterEqual(row["ai_score"], 0)
            self.assertLessEqual(row["ai_score"], 100)
            if row["has_contact"]:
                self.assertTrue(row["public_email"].endswith(".example"))
            else:
                self.assertIsNone(row["public_email"])
            self.assertIsInstance(row["target_markets"], list)
            self.assertTrue(len(row["target_markets"]) >= 1)

    def test_csv_and_jsonl_match(self):
        rows = load_sample()
        with SAMPLE_CSV.open(encoding="utf-8") as f:
            csv_rows = list(csv.DictReader(f))
        self.assertEqual(len(csv_rows), len(rows))
        self.assertEqual(csv_rows[0]["id"], rows[0]["id"])
        self.assertEqual(int(csv_rows[0]["ai_score"]), rows[0]["ai_score"])
        self.assertEqual(len(SAMPLE_JSONL.read_text(encoding="utf-8").splitlines()), 100)

    def test_filters_are_consistent(self):
        rows = load_sample()
        gd = filter_rows(rows, region="广东", min_score=70, has_contact=True)
        self.assertTrue(gd)
        for row in gd:
            self.assertIn("广东", (row["region"], row["province"], row["city"]))
            self.assertGreaterEqual(row["ai_score"], 70)
            self.assertTrue(row["has_contact"])

        exporters = filter_rows(rows, trade_role="manufacturer", target_market="Europe")
        self.assertTrue(exporters)
        for row in exporters:
            self.assertEqual(row["trade_role"], "manufacturer")
            self.assertTrue(any("Europe" in market for market in row["target_markets"]))

        english = filter_rows(rows, has_english_site=True, min_score=80)
        self.assertTrue(english)
        self.assertTrue(all(row["has_english_site"] and row["ai_score"] >= 80 for row in english))

        limited = filter_rows(rows, limit=3)
        self.assertEqual(len(limited), 3)

    def test_summary(self):
        rows = load_sample()
        summary = summarize(rows)
        self.assertEqual(summary["count"], 100)
        self.assertTrue(summary["sample"])
        self.assertIn("lesiai.cn", summary["full_data"])
        self.assertEqual(sum(summary["by_industry"].values()), 100)
        self.assertIsNotNone(summary["mean_score"])

        subset = summarize(filter_rows(rows, industry="智能制造"))
        self.assertGreater(subset["count"], 0)
        self.assertEqual(sum(subset["by_industry"].values()), subset["count"])

    def test_cli_runs(self):
        env = {"PYTHONPATH": str(SRC), "PYTHONIOENCODING": "utf-8", "PATH": __import__("os").environ.get("PATH", "")}
        result = subprocess.run(
            [sys.executable, "-m", "lesiai_data_sample", "stats", "--region", "广东", "--min-score", "70"],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertTrue(payload["sample"])
        self.assertGreater(payload["count"], 0)

        fields = subprocess.run(
            [sys.executable, "-m", "lesiai_data_sample", "fields"],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(fields.returncode, 0, fields.stderr)
        self.assertIn("E/I/R/S/B", fields.stdout)


if __name__ == "__main__":
    unittest.main()
