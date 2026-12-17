"""Mutate one reviewed field per case. Valid references can still cite the wrong claim."""
import copy
import unittest

from jsonschema import ValidationError

from scripts.build_dataset import DATA, ROOT, OUT, read
from scripts.review_controls import check_manifest
from scripts.extract_sources import check_pages
from scripts.validate_evidence import validate


class ReviewControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read(OUT/"studies.json")
        cls.schema = read(ROOT/"schemas/hoce.schema.json")
        validate(cls.data, cls.schema)

    def test_wrong_but_existing_citation_in_every_field(self):
        for i, paper in enumerate(self.data["studies"]):
            for j, test in enumerate(paper["tests"]):
                for field in "HOCE":
                    key = f"{paper['id']}/{test['id']}/{field}"
                    with self.subTest(key=key):
                        damaged = copy.deepcopy(self.data)
                        refs = damaged["studies"][i]["tests"][j][field]["refs"]
                        refs[0] = next(k for k in paper["sources"] if k not in refs)
                        with self.assertRaisesRegex(ValueError, key+" primary citations"):
                            validate(damaged, self.schema)

    def test_wrong_locators(self):
        for i, ref, field, value, reason in [
            (0,"lakeFigure","label","Figure 2B","panel"),
            (1,"ratio","page",6,"locator"),
            (2,"table","where","p. 409","locator"),
            (1,"experiment","visualReview",False,"visual review"),
        ]:
            with self.subTest(ref=ref, field=field):
                damaged = copy.deepcopy(self.data)
                damaged["studies"][i]["sources"][ref][field] = value
                with self.assertRaisesRegex(ValueError, ref+".*"+reason):
                    validate(damaged, self.schema)

    def test_conclusion_and_correction(self):
        damaged = copy.deepcopy(self.data)
        damaged["studies"][0]["conclusionSource"] = "survey"
        with self.assertRaisesRegex(ValueError, "conclusion citation"):
            validate(damaged, self.schema)
        manifest = read(DATA/"manifest.json")
        check_manifest(manifest)
        manifest["leprieur"]["correction"]["doi"] = "10.1371/journal.pbio.0060028.sd001"
        with self.assertRaisesRegex(ValueError, "Dataset S1 correction"):
            check_manifest(manifest)

    def test_missing_units(self):
        damaged = copy.deepcopy(self.data)
        del damaged["studies"][2]["tests"][0]["E"]["plot"]["unit"]
        with self.assertRaisesRegex(ValidationError, "unit"):
            validate(damaged, self.schema)

    def test_excerpt_must_match_cited_page(self):
        study = {"id":"fixture","sources":{"result":{"page":1,"anchor":"Results","excerpt":"significant decline"}}}
        check_pages(study, ["Results: signiﬁcant\ndecline"])
        for text in ["Results: significant increase", "Results: Significant decline",
                     "Results: significant decline, significant decline"]:
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "quoted excerpt"):
                check_pages(study, [text, "significant decline"])

    def test_unrelated_primary_source(self):
        damaged = copy.deepcopy(self.data)
        damaged["studies"][1]["tests"][0]["E"]["primarySource"] = "surveyResults"
        with self.assertRaisesRegex(ValueError, "gu/growth/E primary source"):
            validate(damaged, self.schema)
