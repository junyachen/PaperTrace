"""Local tests on invented data. No model calls, network or LaTeX installation required."""
import copy
import csv
from decimal import Decimal
import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills" / "ccf-a-paper"
EX = ROOT / "assets" / "example"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tables, pairs, drawio, layout = map(load, ("tables", "pairs", "drawio_check", "layout"))


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.plan = tables.read_plan(EX / "design.json")
        self.rows = tables.read_scores(self.plan, EX / "scores.csv")

    def test_different_baselines_per_column_and_negative_gains(self):
        report = tables.render(self.plan, self.rows, delta_row=True)
        self.assertIn("Accuracy = Encoder / Latency = Lexical", report)
        self.assertIn("| +1.50 pp | +1.00 ms |", report)
        self.assertIn("| +1.86 | -25.00 |", report)
        self.assertIn("| -0.50 pp | -0.20 ms |", report)
        self.assertIn("| -0.63 | +5.00 |", report)
        self.assertIn("| w/o context | **80.00** | **3.80** |", report)
        self.assertEqual(report.count("| Revision | <u>79.50</u> | **3.80** |"), 2)

    def test_zero_baseline_and_tie(self):
        for key, values in self.rows.items():
            if key[1] in ("Lexical", "Encoder"):
                values["Accuracy"] = Decimal("0")
        report = tables.render(self.plan, self.rows)
        self.assertEqual(report.count("| n/a |"), 2)
        self.assertIn("Accuracy = Lexical, Encoder", report)

    def test_sd_not_standard_error(self):
        summary = tables.summary(self.plan, self.rows, "Example-A")
        mean, sd = summary["Revision"]["Accuracy"]
        self.assertEqual(mean, Decimal("82"))
        self.assertAlmostEqual(float(sd), 2**.5)

    def test_missing_entire_method(self):
        p = copy.deepcopy(self.plan)
        p["methods"]["extra"] = "baseline"
        with self.assertRaisesRegex(ValueError, "missing"):
            tables.read_scores(p, EX / "scores.csv")

    def test_invalid_rows(self):
        original = (EX / "scores.csv").read_text(encoding="utf-8")
        bad = [original.replace("synthetic-dev-v1", "test", 1),
               original.rstrip()+"\n"+original.splitlines()[-1],
               original.replace(",80,",",nan,",1),
               original.replace(",80,",",109,",1)]
        with TemporaryDirectory() as work:
            path = Path(work) / "scores.csv"
            for data in bad:
                path.write_text(data, encoding="utf-8")
                with self.assertRaises(ValueError):
                    tables.read_scores(self.plan, path)

    def test_tex_escapes(self):
        self.assertEqual(tables.escape("A&B_3%", True), r"A\&B\_3\%")
        report = tables.render(self.plan, self.rows, tex=True, spread=True)
        self.assertIn(r"\textbf{82.00} $\pm$ 1.41", report)
        self.assertEqual(report.count(r"\begin{tabular}"), 4)


class PairTests(unittest.TestCase):
    def setUp(self):
        self.a = pairs.read_rows(EX / "a.csv")
        self.b = pairs.read_rows(EX / "b.csv")

    def test_alignment_independent_of_order(self):
        self.assertEqual(pairs.compare(self.a, self.b)[0][4:], [6,2,2,1,1,1,"+16.67"])
        self.assertEqual(pairs.compare(self.b, self.a)[0][4:], [6,2,1,2,1,-1,"-16.67"])

    def test_no_intersection_fallback(self):
        self.b.pop(next(iter(self.b)))
        with self.assertRaisesRegex(ValueError, "unpaired"):
            pairs.compare(self.a, self.b)

    def test_label_mismatch(self):
        self.b[next(iter(self.b))] = ("invalid","other")
        with self.assertRaisesRegex(ValueError, "truth"):
            pairs.compare(self.a, self.b)

    def test_duplicate_observation(self):
        with TemporaryDirectory() as d:
            p = Path(d) / "pred.csv"
            with p.open("w", encoding="utf-8", newline="") as f:
                row = ["D", "P", "1", "x", "3", "yes", "yes"]
                csv.writer(f).writerows([pairs.HEADER, row, row])
            with self.assertRaisesRegex(ValueError,"duplicate"):
                pairs.read_rows(p)


class FigureTests(unittest.TestCase):
    def test_example_graphs(self):
        for file in ("revision.drawio", "scorer.drawio"):
            page, = drawio.inspect_file(EX / file)
            self.assertGreater(page["edges"], 0)
            self.assertEqual((page["free_ends"], page["hidden"]), (0,0))

    def test_reject_unknown_endpoint(self):
        with TemporaryDirectory() as work:
            p = Path(work) / "bad.drawio"
            xml = (EX / "scorer.drawio").read_text(encoding="utf-8")
            p.write_text(xml.replace('target="gate"', 'target="missing"'), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "target"):
                drawio.inspect_file(p)

    def test_tail_candidates(self):
        def line(y,s,w):
            return {"text":s,"x0":30,"x1":30+w,"top":y,"bottom":y+10}
        words = [line(12,"A long first line",230),line(24,"Another full line",230),
                 line(36,"too short.",48)]
        self.assertEqual(layout.candidates(words,4),[(36,2)])
        self.assertEqual(layout.candidates(words,2),[])


if __name__ == "__main__":
    unittest.main()
