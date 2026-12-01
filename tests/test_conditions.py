import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from paper_agent.checks import check_manuscript
from paper_agent.cli import main
from paper_agent.storage import read_json, write_json
from paper_agent.workflow import apply_response, check_run, prepare


class ConditionTests(unittest.TestCase):
    records = [
        {"id": "ours", "evidence_id": "exp:ours", "status": "completed", "value": 93, "unit": "percent",
         "method": "Model-A", "dataset": "DemoSet", "split": "validation", "metric": "accuracy"},
        {"id": "baseline", "evidence_id": "exp:baseline", "status": "completed", "value": 90, "unit": "percent",
         "method": "baseline", "dataset": "SecondSet", "split": "test", "metric": "precision"},
    ]

    def test_explicit_mismatches_report_cited_field_and_record(self):
        cases = [
            ("We achieve 93% test accuracy.", "split", "validation"),
            ("On the SecondSet dataset, our accuracy is 93%.", "dataset", "DemoSet"),
            ("Our accuracy is 93% on the NewSet dataset.", "dataset", "DemoSet"),
            ("The baseline achieves 93% accuracy.", "method", "Model-A"),
            ("Model-A achieves 93% precision.", "metric", "accuracy"),
            ("Model-A achieves 93% test accuracy (not validation).", "split", "validation"),
        ]
        for line, field, expected in cases:
            with self.subTest(line=line):
                report = check_manuscript(line, self.records, [])
                finding, = report["findings"]
                self.assertEqual(finding["code"], "experiment_condition_mismatch")
                self.assertEqual(finding["conflicting_records"]["exp:ours"][field], expected)
                self.assertEqual(report["numeric_claim_candidates"][0]["status"], "condition_mismatch")

    def test_comparisons_negative_statements_and_missing_metadata(self):
        lines = [
            "Model-A achieves 93% validation accuracy, compared with 90% precision for the baseline.",
            "Compared with the baseline, we obtain 93% validation accuracy.",
            "On DemoSet's validation split, Model-A achieves 93%. No test result was supplied.",
            "We report 93% validation accuracy (not test).",
            "We did not obtain 93% test accuracy.",
            "Model-A achieves 93% accuracy; the statistical test was omitted.",
            "The 93% accuracy estimate is accompanied by a statistical test result.",
        ]
        for line in lines:
            with self.subTest(line=line):
                self.assertFalse(check_manuscript(line, self.records, [])["findings"])
        partial = [self.records[0] | {"split": ""}]
        self.assertFalse(check_manuscript("93% test accuracy.", partial, [])["findings"])
        aliases = [self.records[0] | {"split": "validation set", "metric": "F1-score"}]
        self.assertFalse(check_manuscript("Model-A obtains 93% validation F1.", aliases, [])["findings"])

    def test_matching_values_need_one_compatible_row(self):
        records = [self.records[0], self.records[1] | {"value": 93}]
        self.assertFalse(check_manuscript("The baseline achieves 93% precision on the test split.", records, [])["findings"])
        report = check_manuscript("Model-A achieves 93% accuracy on the test split.", records, [])
        finding, = report["findings"]
        self.assertEqual(finding["conflicting_records"],
                         {"exp:ours": {"split": "validation"},
                          "exp:baseline": {"method": "baseline", "metric": "precision"}})

    def test_cited_condition_mismatch_survives_recheck_after_line_shifts(self):
        # Both rows contain 93%; only the *uncited* row supports the test split.
        records = [self.records[0], self.records[0] | {"id": "other", "evidence_id": "exp:other", "split": "test"}]
        for heading, new_heading in [("Background", "Introduction\nBackground"),
                                     ("Introduction\nBackground", "Background")]:
            with self.subTest(heading=heading), tempfile.TemporaryDirectory() as name:
                root = Path(name)
                original = "Model-A achieves 93% validation accuracy."
                replacement = "Model-A achieves 93% test accuracy."
                paper, experiments, run = root / "paper.md", root / "experiments.json", root / "run"
                paper.write_text(f"{heading}\n{original}\n")
                write_json(experiments, records)
                prepare(paper, run, experiments=experiments)
                materials = read_json(run / "materials.json")
                start = len(heading.splitlines()) + 1
                edits = [
                    {"id": "title", "start_line": 1, "end_line": start - 1, "original": heading,
                     "replacement": new_heading, "kind": "editorial", "rationale": "Adjust heading.",
                     "evidence_ids": []},
                    {"id": "result", "start_line": start, "end_line": start, "original": original,
                     "replacement": replacement, "kind": "evidence_correction", "rationale": "Change split.",
                     "evidence_ids": ["exp:ours"]},
                ]
                response = root / "response.json"
                write_json(response, {"schema_version": 1, "bundle_id": materials["bundle_id"],
                                      "summary": "Review the result.", "reviewed_chunks": ["paper:0001"],
                                      "suggestions": [], "claim_reviews": [], "edits": edits})
                result = apply_response(run, response)
                self.assertEqual(result["state"], "revision_applied_with_findings")
                report = check_run(run)
                finding, = report["revised"]["findings"]
                self.assertEqual(finding["line"], len(new_heading.splitlines()) + 1)
                self.assertEqual(finding["conflicting_records"], {"exp:ours": {"split": "validation"}})
                self.assertEqual(read_json(run / "results/checks.json")["revised"], report["revised"])
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["check", "--run", str(run), "--fail-on-findings"]), 1)
