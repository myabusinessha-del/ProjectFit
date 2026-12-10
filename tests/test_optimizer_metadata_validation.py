import unittest
from copy import deepcopy

from budget_optimizer import optimize_budget_plan
from planner import plan_for


class OptimizerMetadataValidationTests(unittest.TestCase):
    def test_malformed_existing_metadata_fails_closed_without_substitution(self):
        original = plan_for(2400, 180, 400, days=7, use_whey=True)

        for metadata in (None, "invalid", 42, []):
            with self.subTest(metadata=metadata):
                malformed = deepcopy(original)
                malformed["budget_optimization"] = metadata

                optimized = optimize_budget_plan(malformed)

                self.assertFalse(optimized["budget_optimization"]["applied"])
                self.assertEqual(
                    optimized["budget_optimization"]["reason"],
                    "Budget optimization metadata is invalid.",
                )
                self.assertEqual(optimized["daily"], original["daily"])
                self.assertEqual(optimized["estimated_total"], original["estimated_total"])
                self.assertEqual(malformed["budget_optimization"], metadata)
                self.assertNotIn("budget_optimization", original)


if __name__ == "__main__":
    unittest.main()
