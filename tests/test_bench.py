# -*- coding: utf-8 -*-
"""Tests for the harness itself. Standard library only:

    python3 -m unittest discover -s tests -v
"""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bench  # noqa: E402


class TestNormalization(unittest.TestCase):
    def test_alef_forms_fold(self):
        self.assertEqual(bench.normalize("أحمد"), bench.normalize("احمد"))
        self.assertEqual(bench.normalize("إسراء"), bench.normalize("اسراء"))

    def test_ta_marbuta_and_ya_fold(self):
        self.assertEqual(bench.normalize("ساعة"), bench.normalize("ساعه"))
        self.assertEqual(bench.normalize("على"), bench.normalize("علي"))

    def test_diacritics_and_tatweel_removed(self):
        self.assertEqual(bench.normalize("مَـــدْرَسَة"), bench.normalize("مدرسه"))

    def test_arabic_indic_digits(self):
        self.assertEqual(bench.normalize("٠١١١١١١١١١١"), "01111111111")
        self.assertEqual(bench.normalize("٣ ساعات"), "3 ساعات")

    def test_arabic_punctuation_removed(self):
        self.assertNotIn("؟", bench.normalize("مرتين؟"))
        self.assertNotIn("،", bench.normalize("يناير، فبراير"))

    def test_stemming_meets_possessive_forms(self):
        self.assertEqual(bench.stem(bench.normalize("شيفتي")), bench.stem(bench.normalize("شيفت")))
        self.assertEqual(bench.stem(bench.normalize("رقمك")), bench.stem(bench.normalize("رقم")))
        self.assertEqual(bench.stem(bench.normalize("ميزانيتي")), bench.stem(bench.normalize("ميزانية")))


class TestScoring(unittest.TestCase):
    def test_exact(self):
        s = bench.score_answer("القاهرة", "القاهرة")
        self.assertEqual((s["em"], s["contains"], s["f1"]), (1.0, 1.0, 1.0))

    def test_orthographic_variation_still_exact(self):
        self.assertEqual(bench.score_answer("اسراء", "إسراء")["em"], 1.0)

    def test_containment_inside_a_sentence(self):
        s = bench.score_answer("user: ساكن في القاهرة دلوقتي", "القاهرة")
        self.assertEqual(s["contains"], 1.0)
        self.assertEqual(s["em"], 0.0)

    def test_wrong_answer_scores_zero(self):
        s = bench.score_answer("الإسكندرية", "القاهرة")
        self.assertEqual((s["em"], s["contains"], s["f1"]), (0.0, 0.0, 0.0))

    def test_empty_answer_scores_zero(self):
        self.assertEqual(bench.score_answer("", "القاهرة")["contains"], 0.0)


class TestData(unittest.TestCase):
    def setUp(self):
        self.cases = bench.load_cases()

    def test_expected_size(self):
        self.assertEqual(len(self.cases), 24)
        self.assertEqual(sum(len(c["questions"]) for c in self.cases), 24)

    def test_ids_unique(self):
        ids = [c["id"] for c in self.cases]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_competency_covered(self):
        comps = {c["competency"] for c in self.cases}
        self.assertEqual(comps, set(bench.COMPETENCIES))

    def test_schema(self):
        for c in self.cases:
            self.assertGreaterEqual(len(c["sessions"]), 2, c["id"])
            for chunk in c["sessions"]:
                self.assertIsInstance(chunk, list)
                self.assertTrue(all(isinstance(x, str) and x for x in chunk), c["id"])
            for q in c["questions"]:
                self.assertTrue(q["q"] and q["answer"], c["id"])

    def test_text_is_arabic(self):
        for c in self.cases:
            joined = " ".join(sum(c["sessions"], [])) + " ".join(q["q"] for q in c["questions"])
            self.assertTrue(any("\u0600" <= ch <= "\u06ff" for ch in joined), c["id"])


class TestHarness(unittest.TestCase):
    def test_oracle_gets_full_marks(self):
        _, summary = bench.run("oracle")
        self.assertEqual(summary["overall"]["contains"], 1.0)

    def test_nohistory_gets_nothing(self):
        _, summary = bench.run("nohistory")
        self.assertEqual(summary["overall"]["contains"], 0.0)

    def test_the_benchmark_discriminates(self):
        """A system that keeps the conversation must beat one that keeps nothing,
        and a system with arithmetic and revision handling must beat recency."""
        _, h = bench.run("heuristic")
        _, n = bench.run("nohistory")
        _, r = bench.run("recency")
        self.assertGreater(h["overall"]["contains"], n["overall"]["contains"])
        self.assertGreater(h["overall"]["contains"], r["overall"]["contains"])

    def test_runs_are_deterministic(self):
        rows1, s1 = bench.run("lexical")
        rows2, s2 = bench.run("lexical")
        self.assertEqual(rows1, rows2)
        self.assertEqual(s1, s2)


if __name__ == "__main__":
    unittest.main()
