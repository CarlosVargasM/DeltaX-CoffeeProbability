import io
import json
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from central_archive import published


def answer(document):
    return lambda url, timeout: io.BytesIO(json.dumps(document).encode())


class PublishedSources(unittest.TestCase):
    def test_monthly_indices_of_mrv(self):
        document = {"territory": "SV-09", "monthly": [{"month": "2026-11", "status": "complete", "totals": {
            "NDVI": {"area_weighted_mean": .7, "area_coverage_fraction": .9}}}]}
        row, = published("mrv", "SV-09", answer(document))
        self.assertEqual((row["indicator"], row["value"], row["coverage_fraction"]), ("NDVI", .7, .9))

    def test_stock_of_earth_engine_keeps_the_partial_month_marked(self):
        document = {"territory": {"id": "SV-09"}, "months": [{"month": "2026-12", "partial": True, "ndvi_mean": .5, "co2_t": None}]}
        rows = list(published("earthengine", "SV-09", answer(document)))
        self.assertEqual([(r["indicator"], r["value"], r["partial"]) for r in rows], [("ndvi_mean", .5, True)])

    def test_another_territory_is_rejected(self):
        with self.assertRaises(ValueError):
            list(published("mrv", "SV-09", answer({"territory": "SV-01", "monthly": []})))


if __name__ == "__main__":
    unittest.main()
