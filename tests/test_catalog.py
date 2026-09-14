import unittest

from catalog.algorithm_catalog import AlgorithmCatalog
from Models.Algorithm import Algorithm
from Models.ObjectType import ObjectType


class CatalogTests(unittest.TestCase):
    def test_input_index_returns_only_matching_algorithms(self):
        raw = ObjectType("RawData")
        clean = ObjectType("CleanData")
        report = ObjectType("Report")
        clean_alg = Algorithm("clean", raw, clean)
        report_alg = Algorithm("report", clean, report)

        catalog = AlgorithmCatalog()
        catalog.add_algorithm(clean_alg)
        catalog.add_algorithm(report_alg)

        self.assertEqual(catalog.get_by_input(raw), [clean_alg])
        self.assertEqual(catalog.get_by_input(clean), [report_alg])

    def test_duplicate_algorithm_is_not_added_twice(self):
        raw = ObjectType("RawData")
        clean = ObjectType("CleanData")
        alg = Algorithm("clean", raw, clean)
        catalog = AlgorithmCatalog()
        catalog.add_algorithm(alg)
        catalog.add_algorithm(alg)
        self.assertEqual(len(catalog.get_all()), 1)


if __name__ == "__main__":
    unittest.main()
