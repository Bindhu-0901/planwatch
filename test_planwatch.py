import json
import unittest
from pathlib import Path

from planwatch import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(Path(__file__).with_name("examples").joinpath("demo.json").read_text())
        self.volume = self.plan["resource_changes"][0]["change"]

    def test_demo(self):
        self.assertEqual([r["reasons"] for r in review(self.plan)],
                         [["volume growth +200 GiB"], ["new NAT gateway"], ["replacement"]])

    def test_threshold(self):
        self.assertEqual(len(review(self.plan, 200)), 3)
        self.assertEqual(len(review(self.plan, 201)), 2)

    def test_unknown(self):
        self.volume["after_unknown"] = {"size": True}
        self.assertEqual(review(self.plan)[0]["reasons"], ["volume size unknown"])

    def test_delete(self):
        self.volume["actions"] = ["delete"]
        self.assertEqual(review(self.plan)[0]["reasons"], ["deletion"])

    def test_empty(self):
        self.assertEqual(review({"resource_changes": []}), [])

    def test_incomplete(self):
        self.plan["complete"] = False
        with self.assertRaises(ValueError):
            review(self.plan)

    def test_new_volume(self):
        self.volume.update(actions=["create"], before=None)
        self.assertEqual(review(self.plan)[0]["reasons"], ["volume growth +250 GiB"])
