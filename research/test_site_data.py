import csv
import tempfile
import unittest
from pathlib import Path

from research.build_site_data import build_payload, render_js

ROOT = Path(__file__).resolve().parents[1]


class SiteDataTests(unittest.TestCase):
    def test_chart_metrics_match_the_preserved_csv(self):
        payload = build_payload()
        adjacent = payload["results"]["adjacent"]
        rook = payload["results"]["rook"]
        self.assertEqual(payload["paired_seed_count"], 500)
        self.assertEqual(adjacent["reasons"], {"no_pieces": 327, "no_legal_move": 9, "turn_cap": 164})
        self.assertEqual(rook["reasons"], {"no_pieces": 413, "no_legal_move": 17, "turn_cap": 70})
        self.assertEqual((adjacent["terminal_percent"], rook["terminal_percent"]), (67.2, 86.0))
        self.assertEqual((adjacent["median_turns"], rook["median_turns"]), (2162, 1499.5))
        self.assertEqual((adjacent["mean_captures"], rook["mean_captures"]), (50.436, 50.906))

    def test_generated_static_data_contains_registry_sources_and_metrics(self):
        payload = build_payload()
        javascript = render_js(payload)
        self.assertIn("window.DIAGRAMMA_SITE_DATA", javascript)
        self.assertIn("Pollux", javascript)
        self.assertIn("simulation_v2_500x2.csv", javascript)
        self.assertEqual(len(payload["sources"]), 23)
        self.assertEqual(
            set(payload["exhibit_notes"]),
            {source["ID"] for source in payload["sources"]},
        )
        for note in payload["exhibit_notes"].values():
            self.assertTrue(note["says"])
            self.assertTrue(note["inference"])
            self.assertTrue(note["limit"])

    def test_invalid_censoring_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            temp_csv = Path(directory) / "bad.csv"
            with (ROOT / "research/simulation_v2_500x2.csv").open(
                newline="", encoding="utf-8-sig"
            ) as source_file:
                rows = list(csv.DictReader(source_file))
                fields = rows[0].keys()
            rows[0]["censored"] = "False"
            with temp_csv.open("w", newline="", encoding="utf-8") as output_file:
                writer = csv.DictWriter(output_file, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "inconsistent"):
                build_payload(csv_path=temp_csv)


if __name__ == "__main__":
    unittest.main()
