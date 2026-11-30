import csv
from pathlib import Path
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
CATALOG = REPO_ROOT / "configuration" / "sites" / "lesotho" / "backend"


def read(domain, name):
    with (CATALOG / domain / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class LesothoCatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sections = read("test-sections", "lesotho-test-sections.csv")
        cls.samples = read("sample-types", "lesotho-sample-types.csv")
        cls.tests = read("tests", "lesotho-tests.csv")
        cls.panels = read("panels", "lesotho-panels.csv")
        cls.units = read("units-of-measure", "lesotho-demo-units.csv")
        cls.dictionaries = read("dictionaries", "lesotho-demo-results.csv")
        cls.results = read("test-results", "lesotho-demo-test-results.csv")
        cls.limits = read("result-limits", "lesotho-demo-result-limits.csv")

        cls.local_sections = [row for row in cls.sections if row["source"] == "Lesotho workbook: Start here"]
        cls.local_samples = [
            row
            for row in cls.samples
            if not row["reviewNote"].startswith(("installer baseline", "migration baseline"))
        ]
        cls.local_tests = [row for row in cls.tests if row["sourceId"].startswith("LS-")]
        cls.demo_components = [row for row in cls.tests if row["sourceId"].startswith("DEMO-LS-")]
        cls.local_panels = [row for row in cls.panels if row["sourceId"].startswith("LS-")]

    def test_workbook_candidate_counts_are_preserved(self):
        self.assertEqual(len(self.local_sections), 8)
        self.assertEqual(len(self.local_samples), 14)
        self.assertEqual(len(self.local_tests), 160)
        self.assertEqual(len(self.demo_components), 32)
        self.assertEqual(len(self.local_panels), 17)
        candidate_ids = {row["sourceId"] for row in self.local_tests + self.local_panels}
        self.assertEqual(candidate_ids, {f"LS-{number:03d}" for number in range(1, 178)})

    def test_every_reference_resolves_inside_the_site_catalog(self):
        sections = {row["testSectionName"] for row in self.local_sections}
        samples = {row["description"] for row in self.local_samples}
        self.assertEqual(
            sections,
            {"Microbiology", "Clinical Chemistry", "Cytology", "Haematology", "Histology", "Molecular", "PCR", "TB"},
        )
        for row in self.local_tests:
            self.assertIn(row["testSection"], sections, row["sourceId"])
            for sample in row["sampleType"].split("|"):
                self.assertIn(sample, samples, row["sourceId"])
        for row in self.local_panels:
            for sample in row["sampleTypes"].split("|"):
                self.assertIn(sample, samples, row["sourceId"])

    def test_demo_examinations_and_panels_are_active_and_unmistakably_non_clinical(self):
        for row in self.local_tests:
            self.assertEqual(row["isActive"], "Y", row["sourceId"])
            self.assertEqual(row["isOrderable"], "Y", row["sourceId"])
            self.assertEqual(row["isReportable"], "Y", row["sourceId"])
            self.assertEqual(row["localCode"], row["sourceId"])
            self.assertTrue(row["localization:en"].startswith("DEMO - "), row["sourceId"])
            self.assert_demo_markers(row)
        for row in self.demo_components:
            self.assertEqual(row["isActive"], "Y", row["sourceId"])
            self.assertEqual(row["isOrderable"], "Y", row["sourceId"])
            self.assertEqual(row["resultType"], "NUMERIC", row["sourceId"])
            self.assertTrue(row["testName"].startswith("DEMO - "), row["sourceId"])
            self.assert_demo_markers(row)
        for row in self.local_panels:
            self.assertEqual(row["isActive"], "Y", row["sourceId"])
            self.assertNotEqual(row["tests"], "", row["sourceId"])
            self.assertTrue(row["localization:en"].startswith("DEMO - "), row["sourceId"])
            self.assert_demo_markers(row)

    def test_demo_result_metadata_is_complete_and_resolves(self):
        demo_tests = self.local_tests + self.demo_components
        test_names = {row["testName"] for row in demo_tests}
        results_by_test = {}
        for row in self.results:
            self.assertIn(row["testName"], test_names, row["sourceId"])
            self.assert_demo_markers(row)
            results_by_test.setdefault(row["testName"], []).append(row)
        self.assertEqual(len(self.results), 202)
        self.assertEqual(set(results_by_test), test_names)
        for test in demo_tests:
            expected = 3 if test["resultType"] == "CODED" else 1
            self.assertEqual(len(results_by_test[test["testName"]]), expected, test["sourceId"])

        numeric_names = {row["testName"] for row in demo_tests if row["resultType"] == "NUMERIC"}
        self.assertEqual(len(numeric_names), 58)
        self.assertEqual({row["testName"] for row in self.limits}, numeric_names)
        for row in self.limits:
            self.assertEqual((row["lowNormal"], row["highNormal"]), ("10", "20"))
            self.assertEqual((row["lowCritical"], row["highCritical"]), ("0", "30"))
            self.assert_demo_markers(row)

        self.assertEqual(len(self.units), 1)
        self.assertEqual(self.units[0]["name"], "DEMO_UNIT")
        self.assert_demo_markers(self.units[0])
        self.assertEqual(
            {row["dictEntry"] for row in self.dictionaries},
            {"DEMO - Option A", "DEMO - Option B", "DEMO - Inconclusive"},
        )
        for row in self.dictionaries:
            self.assert_demo_markers(row)

        for panel in self.local_panels:
            for member in panel["tests"].split("|"):
                self.assertIn(member, test_names, panel["sourceId"])

    def test_loader_column_limits_and_identity_are_valid(self):
        codes = [row["localCode"] for row in self.local_tests + self.demo_components]
        self.assertEqual(len(codes), len(set(codes)))
        for row in self.sections:
            self.assertLessEqual(len(row["testSectionName"]), 20)
        for row in self.samples:
            self.assertLessEqual(len(row["description"]), 40)
            self.assertLessEqual(len(row["localAbbreviation"]), 10)
        for row in self.local_tests + self.demo_components:
            self.assertLessEqual(len(row["testName"]), 60)
            self.assertLessEqual(len(row["localCode"]), 10)

    def test_installer_catalog_is_retired_without_deleting_rows(self):
        baseline_sections = [
            row
            for row in self.sections
            if row["source"].startswith(("installer baseline", "migration baseline"))
        ]
        baseline_samples = [
            row
            for row in self.samples
            if row["reviewNote"].startswith(("installer baseline", "migration baseline"))
        ]
        baseline_tests = [
            row
            for row in self.tests
            if row["sourceId"].startswith(("INSTALLER-", "MIGRATION-"))
        ]
        baseline_panels = [row for row in self.panels if row["sourceId"].startswith("INSTALLER-")]
        self.assertEqual(
            (
                len(baseline_sections),
                len(baseline_samples),
                len(baseline_tests),
                len(baseline_panels),
            ),
            (18, 14, 175, 4),
        )
        self.assertTrue(all(row["isActive"] == "N" for row in baseline_sections))
        self.assertTrue(all(row["isActive"] == "N" for row in baseline_samples))
        self.assertTrue(all(row["isActive"] == "N" and row["isOrderable"] == "N" for row in baseline_tests))
        self.assertTrue(all(row["isActive"] == "N" for row in baseline_panels))

    def assert_demo_markers(self, row):
        self.assertEqual(row["environment"], "DEMO ONLY")
        self.assertEqual(row["clinicalApproval"], "NOT CLINICALLY VALIDATED")
        self.assertEqual(row["importStatus"], "APPROVED FOR NON-CLINICAL DEMO ONLY")


if __name__ == "__main__":
    unittest.main()
