import unittest

from Models.ObjectType import ObjectType
from Models.Algorithm import Algorithm
from Models.Pipeline import Pipeline


class PipelineModelTests(unittest.TestCase):
    def test_type_compatible_steps_are_accepted(self):
        raw = ObjectType("RawData")
        clean = ObjectType("CleanData")
        report = ObjectType("Report")
        clean_alg = Algorithm("clean", raw, clean, 1.0)
        report_alg = Algorithm("report", clean, report, 2.0)

        pipeline = Pipeline(raw)
        pipeline.add_step(clean_alg)
        pipeline.add_step(report_alg)

        self.assertEqual(pipeline.get_last_output(), report)
        self.assertEqual(pipeline.get_total_cost(), 3.0)

    def test_incompatible_step_is_rejected(self):
        raw = ObjectType("RawData")
        clean = ObjectType("CleanData")
        report = ObjectType("Report")
        wrong = Algorithm("wrong", clean, report)

        pipeline = Pipeline(raw)
        with self.assertRaises(ValueError):
            pipeline.add_step(wrong)

    def test_repeated_object_types_and_algorithms_are_allowed(self):
        a = ObjectType("A")
        b = ObjectType("B")
        forward = Algorithm("forward", a, b, 1.0)
        backward = Algorithm("backward", b, a, 1.0)

        pipeline = Pipeline(a)
        pipeline.add_step(forward)
        pipeline.add_step(backward)
        pipeline.add_step(forward)

        self.assertEqual(pipeline.get_last_output(), b)
        self.assertEqual(
            [step.algorithm.name for step in pipeline.steps],
            ["forward", "backward", "forward"],
        )


if __name__ == "__main__":
    unittest.main()
