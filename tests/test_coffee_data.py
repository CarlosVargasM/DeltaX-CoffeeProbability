"""The published coffee file must stay real, labelled and free of unapproved classification."""
import json
import math
import pathlib
import unittest

DATA = json.loads((pathlib.Path(__file__).resolve().parents[1] / "data" / "coffee.json").read_text(encoding="utf-8"))


class CoffeeDataTest(unittest.TestCase):
    def test_provenance(self):
        self.assertEqual(DATA["model"], "2026a")
        self.assertEqual(DATA["attribution"], "Produced by Google for the Forest Data Partnership")
        self.assertRegex(DATA["run_url"], r"^https://github\.com/CarlosVargasM/DeltaX-EarthEngine/actions/runs/\d+$")
        self.assertRegex(DATA["geometry_source"], r"/DeltaX-MRV/blob/[0-9a-f]{40}/engine/DeltaX-Master-Geometries\.json$")

    def test_one_record_per_territory_and_official_year(self):
        keys = [(r["id"], r["year"]) for r in DATA["records"]]
        self.assertEqual(len(keys), len(set(keys)))
        self.assertLessEqual({y for _, y in keys}, {2018, 2020, 2022, 2024})

    def test_values(self):
        for r in DATA["records"]:
            with self.subTest(r["id"], year=r["year"]):
                self.assertTrue(math.isfinite(r["probability_mean"]) and 0 <= r["probability_mean"] <= 1)
                self.assertGreater(r["observed_ha"], 0)
                self.assertRegex(r["geometry_sha256"], r"^[0-9a-f]{64}$")

    def test_candidate_parcels_are_never_classified_as_coffee(self):
        for r in DATA["records"]:
            if r["geometry_scope"] == "ftw_candidate_parcels_not_cooperative_boundary":
                self.assertIsNone(r["classified_ha"])
                self.assertIsNone(r["threshold"])

    def test_archive_panel_states_its_candidate_geometry(self):
        page = (pathlib.Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="sv05Scope" role="note"', page)
        self.assertIn("set('sv05Scope','Observaciones y celdas calculadas sobre parcelas candidatas", page)


if __name__ == "__main__":
    unittest.main()
