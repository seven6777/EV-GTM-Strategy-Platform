import unittest

from ev_gtm.data.loaders import DataRepository


class DataLayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repository = DataRepository()
        cls.bundle = cls.repository.load()

    def test_frozen_data_loads_and_validates(self):
        report = self.repository.validation_report
        self.assertTrue(report.is_valid)
        self.assertEqual(report.row_counts, {"markets": 30, "products": 18, "channels": 12})

    def test_primary_keys_are_unique(self):
        self.assertTrue(self.bundle.markets["city_id"].is_unique)
        self.assertTrue(self.bundle.products["product_id"].is_unique)
        self.assertTrue(self.bundle.channels["case_id"].is_unique)

    def test_source_files_are_not_mutated_by_load(self):
        self.assertEqual(list(self.bundle.markets.columns)[0], "city_id")
        self.assertNotIn("gdp_per_capita", self.bundle.markets.columns)


if __name__ == "__main__":
    unittest.main()

