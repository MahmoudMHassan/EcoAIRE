import csv
import copy
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from jsonschema import ValidationError
from openpyxl import Workbook

from scripts.build_dataset import EXTRACTS, OUT, ROOT, read, build, compare
from scripts.extract_sources import check_pages, verify_files, verify_results
from scripts.screen_workbook import key, screen, summary
from scripts.validate_evidence import validate


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.data = read(OUT/"studies.json")
        self.schema = read(ROOT/"schemas/hoce.schema.json")
        validate(self.data, self.schema)

    def test_growth_and_establishment_scope(self):
        tests = {t["id"]: t for s in self.data["studies"] for t in s["tests"]}
        growth = tests["growth"]
        self.assertEqual(growth["H"]["stage"], "Two-week growth after stocking")
        self.assertIn("five richness levels", growth["E"]["reason"])
        self.assertIn("seven species combinations", growth["E"]["reason"])
        basins = tests["basins"]["E"]
        self.assertIn("Direct for established species counts", basins["directness"])
        self.assertIn("indirect for the probability of establishment per introduction", basins["directness"])
        self.assertEqual((growth["E"]["verdict"], basins["verdict"]), ("Supports", "Neutral"))

    def test_build(self):
        with TemporaryDirectory() as tmp:
            stage = Path(tmp)
            build(stage)
            for name in ("studies.js", "studies.json"):
                current = (ROOT/"data" if name.endswith(".js") else OUT)/name
                self.assertEqual(current.read_bytes(), (stage/name).read_bytes())

    def test_reject_wrong_workbook(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"wrong.xlsx"
            book = Workbook()
            book.active.title = "Relevant papers"
            book.active["A1"]="Enemy release"
            book.save(path)
            with self.assertRaisesRegex(ValueError,"biotic resistance"):
                screen(path, [], Path(tmp)/"out.csv")

    def test_extract_drift(self):
        with TemporaryDirectory() as tmp:
            stage = Path(tmp)
            for name in EXTRACTS:
                shutil.copyfile(OUT/name, stage/name)
            for name in ("candidates.csv", "source_locations.json", "results.json"):
                with self.subTest(name=name):
                    path = stage/name
                    original = path.read_bytes()
                    path.write_bytes(original + b" ")
                    with self.assertRaisesRegex(ValueError, name):
                        build(stage, extracts=stage)
                    self.assertFalse((stage/"studies.json").exists())
                    path.write_bytes(original)

    def test_compare_does_not_repair_stale_data(self):
        with TemporaryDirectory() as tmp:
            stage = Path(tmp)
            path = stage/"studies.json"
            path.write_bytes(b"stale")
            with self.assertRaisesRegex(ValueError, "studies.json"):
                compare(stage, ["studies.json"])
            self.assertEqual(path.read_bytes(), b"stale")

    def test_ambiguous_anchor(self):
        study = {"id":"paper","sources":{"table":{"page":1,"anchor":"Table 1"}}}
        with self.assertRaisesRegex(ValueError, "2 matches"):
            check_pages(study, ["Table 1 and TABLE   1"])

    def test_screen_rows(self):
        with TemporaryDirectory() as tmp:
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Relevant papers"
            sheet["A1"] = "Biotic resistance hypothesis"
            sheet["B3"], sheet["C3"] = "Year", "Title"
            sheet["E3"] = "Supported/Undecided/Questioned"
            sheet["F3"], sheet["G3"] = "Number of native species/Other", "susceptibility"
            sheet["AF3"] = "Terrestrial/Freshwater/Marine"
            for n in range(4, 174):
                sheet[f"B{n}"], sheet[f"C{n}"] = 2010, f"Test {n}"
                sheet[f"AF{n}"] = "Marine"
            sheet["AF4"] = " FreshWATER "
            sheet["AF5"] = "Freshwater"
            sheet["C5"] = " Test   4 "
            sheet["AF6"] = "Freshwater and marine"
            path = Path(tmp)/"source.xlsx"
            out = Path(tmp)/"out.csv"
            workbook.save(path)
            screen(path, [], out)
            with out.open() as file:
                rows = list(csv.DictReader(file))
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[0]["group"], rows[1]["group"])
            self.assertEqual(rows[0]["habitat"], "freshwater")
            self.assertEqual(rows[2]["habitat"], "freshwater and marine")
            for title, reason in [("Test 4","freshwater-only"), ("Test 6","freshwater-only"),
                                  ("Test 8","Unmatched selection")]:
                with self.subTest(title=title), self.assertRaisesRegex(ValueError, reason):
                    screen(path, [dict(title=title, year=2010, id="sample")], out)
            for cell, value, reason in [("F3","wrong","column 6"), ("G3","wrong","column 7"),
                                        ("AF4","nonfreshwater","AF4"), ("C173",None,"170 titled")]:
                original = sheet[cell].value
                sheet[cell] = value
                workbook.save(path)
                with self.subTest(cell=cell), self.assertRaisesRegex(ValueError, reason):
                    screen(path, [], out)
                sheet[cell] = original

    def test_duplicates(self):
        self.assertEqual(key("  A  PAPER ",2006),key("a paper","2006"))
        self.assertNotEqual(key("a paper",2007),key("a paper",2006))
        with (OUT/"candidates.csv").open(encoding="utf8") as file:
            rows = list(csv.DictReader(file))
        next(r for r in rows if r["row"] == "15")["outcome"] = "Establishment success"
        with self.assertRaisesRegex(ValueError, "distinct outcomes"):
            summary(rows, 170)

    def test_table_order(self):
        heading = "Table 1. Spearman Rank Correlation (n = 597)"
        acceptance = "Biotic acceptance hypothesis Number of native species 0.093 0.062"
        resistance = "Biotic resistance hypothesis Number of native species –0.034 0.400"
        footnote = "p , 0.006 (Bonferroni"
        pages = [""] * 3
        verify_results("leprieur", pages + [" ".join([heading, acceptance, resistance, footnote])])
        with self.assertRaisesRegex(ValueError, "page 4"):
            verify_results("leprieur", pages + [" ".join([heading, resistance, acceptance, footnote])])

    def test_missing_and_changed_source(self):
        with TemporaryDirectory() as tmp:
            spec = {"paper":{"file":"source.pdf","sha256":"old","url":"https://example.org"}}
            with self.assertRaisesRegex(ValueError,"Missing"):
                verify_files(Path(tmp),spec)
            (Path(tmp)/"source.pdf").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                verify_files(Path(tmp),spec)

    def test_page_and_sign(self):
        study = {"id":"paper","sources":{"test":{"page":2,"anchor":"−0.034"}}}
        check_pages(study, ["","−0.034"])
        for pages in [["−0.034"],["−0.034","+0.034"]]:
            with self.assertRaisesRegex(ValueError,"PDF page 2"):
                check_pages(study,pages)

    def test_swapped_survey_labels(self):
        share, mass = self.data["studies"][1]["tests"][1]["E"]["plot"]["values"]
        share["label"], mass["label"] = mass["label"], share["label"]
        with self.assertRaisesRegex(ValueError, "Gu Figures 4–5"):
            validate(self.data, self.schema)

    def test_bad_evidence(self):
        for study, test, field, value, reason in [
            (0,0,"E.verdict","Supports","reviewed verdict"),
            (0,1,"H.expectedDirection","Positive","direction"),
            (0,2,"E.plot.unit","lakes","plot.unit"),
            (0,2,"E.plot.values.0.label","Higher occurrence","Table 1B"),
            (1,1,"E.plot.values.0.source","mass","Figures 4–5"),
            (1,1,"E.plot.values.0.value",.458,"Figures 4–5"),
            (1,1,"E.plot.values.0.p","= 0.001","Figures 4–5"),
            (1,1,"E.plot.values.1.direction","Positive","Figures 4–5"),
            (1,0,"E.plot.uncertaintyType","SD","Gu 07p4"),
            (1,0,"E.plot.values.2.plusMinus",0.91,"Gu 07p6"),
            (0,1,"E.plot.values.1.value",38,"Capers p. 3137"),
            (2,0,"E.plot.significanceRule","p < 0.05","Bonferroni"),
            (1,0,"E.plot.anova.f",39.02,"Gu ANOVA"),
            (0,2,"E.plot.coefficients.4.p","= 0.0001","Table 1B coefficients"),
            (0,2,"E.plot.coefficients.1.estimate",.3482,"Table 1B coefficients"),
            (2,0,"E.plot.value",.034,"final row"),
            (2,0,"E.plot.n",1055,"final row"),
            (2,0,"E.plot.row","Biotic acceptance hypothesis","final row"),
            (1,0,"E.plot.unit","grams","gu/growth/E.plot.unit"),
            (1,0,"E.plot.regression.population","Means","Fig 6 regression"),
            (1,1,"E.plot.n",5,"survey count"),
            (1,1,"C.inference","Causal","design"),
            (1,0,"E.refs",["mass","experimentResults"],"primary citations"),
            (0,0,"H.refs",["missing"],"unknown source"),
            (0,0,"E.refs",[],"non-empty|too short|should be non-empty"),
            (0,2,"E.plot.sampleSize",5644,"Table 1B")
        ]:
            with self.subTest(field=field):
                data = copy.deepcopy(self.data)
                target = data["studies"][study]["tests"][test]
                *keys,last = field.split(".")
                for k in keys:
                    target = target[int(k) if isinstance(target, list) else k]
                target[last] = value
                with self.assertRaisesRegex((ValueError,ValidationError),reason):
                    validate(data,self.schema)
