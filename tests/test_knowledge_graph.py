"""Check the graph a consumer actually reads, independently of JSON layout."""
import unittest

from rdflib import Graph, Namespace, RDF, URIRef

from scripts.build_dataset import OUT, ROOT, read

ECO = Namespace("https://mahmoudmhassan.github.io/EcoAIRE/data/processed/biotic-resistance.jsonld#")
SCHEMA = Namespace("https://schema.org/")
PROV = Namespace("http://www.w3.org/ns/prov#")


class KnowledgeGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = Graph().parse(OUT / "biotic-resistance.jsonld", format="json-ld")
        cls.data = read(OUT / "studies.json")

    def test_published_query(self):
        rows = list(self.graph.query((ROOT / "docs/evidence.rq").read_text()))
        self.assertEqual(len(rows), 6)
        self.assertEqual({row.test: (str(row.verdict), str(row.page).split("#page=")[1])
                          for row in rows}, {
            ECO.lakes: ("Neutral", "5"), ECO.plots: ("Neutral", "3"),
            ECO.density: ("Neutral", "6"), ECO.growth: ("Supports", "6"),
            ECO.survey: ("Supports", "6"), ECO.basins: ("Neutral", "4"),
        })

    def test_scope_and_provenance(self):
        g = self.graph
        for kind, count in [(SCHEMA.ScholarlyArticle, 3), (ECO.Test, 6), (ECO.Hypothesis, 1),
                            (ECO.SourceLocation, 29), (ECO.WorkbookAssessment, 3)]:
            self.assertEqual(len(set(g.subjects(RDF.type, kind))), count)
        for study in self.data["studies"]:
            article = URIRef("https://doi.org/" + study["doi"])
            self.assertIsNone(g.value(article, ECO.verdict))
            assessment = g.value(article, ECO.workbookAssessment)
            self.assertEqual(str(g.value(assessment, ECO.stance)), study["expert"]["stance"])
            for test in study["tests"]:
                identity = ECO[test["id"]]
                self.assertEqual(g.value(identity, ECO.publication), article)
                self.assertEqual(g.value(identity, ECO.hypothesis), ECO["biotic-resistance"])
                evidence = g.value(identity, ECO.evidence)
                self.assertEqual(str(g.value(evidence, ECO.limitation)), test["E"]["limitation"])
                for key, field in zip("HOCE", ("prediction", "measurement", "context", "evidence")):
                    node = g.value(identity, ECO[field])
                    refs = set(g.objects(node, PROV.wasDerivedFrom))
                    self.assertEqual(refs, {ECO[study["id"]+"-source-"+r] for r in test[key]["refs"]})
                    for ref in refs:
                        self.assertEqual(g.value(ref, SCHEMA.isPartOf), article)
                self.assertEqual(g.value(evidence, ECO.assesses), g.value(identity, ECO.prediction))

    def test_numerical_results(self):
        g = self.graph
        survey = ECO["survey-result"]
        self.assertEqual({(g.value(v, ECO.value).toPython(), str(g.value(v, ECO.p)),
                           str(g.value(v, ECO.source))) for v in g.objects(survey, ECO["values"])},
                         {(0.798, "< 0.001", str(ECO["gu-source-ratio"])),
                          (0.458, "= 0.004", str(ECO["gu-source-mass"]))})
        counts = g.objects(ECO["plots-result"], ECO["values"])
        derived = next(v for v in counts if g.value(v, ECO.calculation))
        self.assertEqual(g.value(derived, ECO.value).toPython(), 37)
        anova = g.value(ECO["growth-result"], ECO.anova)
        self.assertEqual([x.toPython() for x in g.items(g.value(anova, ECO.df))], [4, 16])
        self.assertEqual(str(g.value(ECO["basins-result"], ECO.p)), "0.400")
