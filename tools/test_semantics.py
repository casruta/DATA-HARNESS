import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from build_lexicon import concordance
from check_semantics import fingerprints, scan, verify


class SemanticReview(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.lexicon, self.sources, self.review = [base / x for x in ("book", "quotes", "record")]
        self.sources.write_text("source_id,excerpt\nA1,The project opened.\nA2,The project opened.\n")
        self.book = {
            "languages": ["en", "fr"],
            "terms": {"unit": {"forms": ["project"], "evidence": {"A1": "project opened"},
                               "en": {"meaning": "One development", "example": "The project opened."},
                               "fr": {"meaning": "Un projet", "example": "Le projet a ouvert."}}},
            "terminology": {"unit": {"term": "unit", "en": [r"\d+ disputes", "Counting projects?"],
                                      "fr": [r"\d+ dossiers", "Des projets?"]}},
            "reasoning": {"cause": {"term": "unit", "en": [r"objected.{1,40}therefore", "Evidence?"],
                                    "fr": [r"opposé.{1,40}donc", "Quelle preuve?"]}}}
        self.lexicon.write_text(json.dumps(self.book))
        self.texts = {"en": "17 projects", "fr": "17 projets"}
        self.record = {"sha256": fingerprints(self.texts, self.lexicon, self.sources),
                       "reader": dict(name="R", decision="pass", notes="Understood the counts."),
                       "verifier": dict(name="V", decision="pass", notes="Recounted project IDs.")}
        self.review.write_text(json.dumps(self.record))

    def test_rows_and_duplicates(self):
        counts = concordance(self.book, self.sources)
        self.assertEqual(counts, dict(passages=2, distinct_texts=1, matching_rows={"unit": {"project": 2}}))
        self.sources.write_text("source_id,excerpt\nA1,project opened\nA1,project opened\n")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            concordance(self.book, self.sources)

    def test_wrong_or_missing_passage(self):
        for evidence in ({"A1": "project closed"}, {"Z9": "project opened"}, {}):
            self.book["terms"]["unit"]["evidence"] = evidence
            with self.assertRaises(ValueError):
                concordance(self.book, self.sources)

    def test_markdown(self):
        text = '---\ntitle: 17 disputes\n---\n# 17 disputes\n| [17 disputes](a) |\n![17 disputes](b)'
        flags = list(scan(text, "en", self.book))
        self.assertEqual([item["line"] for item in flags], [4, 5, 6])
        self.assertEqual(flags[0]["sources"], ["A1"])
        self.assertEqual(list(scan('> 17 disputes\n“17 disputes” "17 disputes" `17 disputes`\n~~~\n17 disputes\n~~~', "en", self.book)), [])
        self.assertEqual(list(scan('« 17 dossiers »', "fr", self.book)), [])

    def test_paragraph_boundaries(self):
        for lang, left, right in [("en", "They objected.", "Therefore"), ("fr", "Il s’est opposé.", "Donc")]:
            self.assertEqual(next(scan(left + "\n" + right, lang, self.book))["rule"], "cause")
            self.assertFalse(list(scan(left + "\n\n" + right, lang, self.book)))

    def check(self):
        verify(self.texts, self.lexicon, self.sources, self.review)

    def test_review(self):
        self.check()
        for field, value in (("name", " r "), ("decision", "pending"), ("notes", " ")):
            record = self.record | {"verifier": self.record["verifier"] | {field: value}}
            self.review.write_text(json.dumps(record))
            with self.assertRaisesRegex(ValueError, "verifier"):
                self.check()

    def test_stale_and_incomplete(self):
        self.texts["fr"] += "."
        with self.assertRaisesRegex(ValueError, "changed"):
            self.check()
        self.texts.pop("fr")
        with self.assertRaisesRegex(ValueError, "every edition"):
            self.check()

    def test_sources_and_rules_change(self):
        for path in [self.lexicon, self.sources]:
            before = path.read_text()
            path.write_text(before + "\n")
            with self.assertRaisesRegex(ValueError, "changed"):
                self.check()
            path.write_text(before)

    def test_review_cannot_override_flags(self):
        self.texts["fr"] = "17 dossiers"
        self.record["sha256"] = fingerprints(self.texts, self.lexicon, self.sources)
        self.review.write_text(json.dumps(self.record))
        with self.assertRaisesRegex(ValueError, "Des projets"):
            self.check()

    def test_argument_review_and_staleness(self):
        self.texts = {
            "en": "# Pipelines: approvals reversed\n\n## Introduction\nAn opening.\n\n## Results\n\n### Gateway\nA court set the approval aside.\n\n### Trans Mountain\nCabinet renewed the approval.\n\n## Conclusion\nApprovals and outcomes differ.",
            "fr": "# Pipelines : autorisations annulées\n\n## Introduction\nUn exemple.\n\n## Faits saillants\nUne synthèse.\n\n## Résultats\n\n### Trans Mountain\nLe Cabinet a renouvelé l’autorisation.\n\n### Gateway\nLa cour a annulé l’autorisation.\n\n## Conclusion\nLes résultats diffèrent.",
        }
        a = dict(id="gateway", line=8, relationship="supports", evidence_ids=["A1"],
                 reason="The ruling changed a legal approval.",
                 limit="It does not prove the final rejection was inevitable.")
        b = dict(id="trans-mountain", line=11, relationship="qualifies", evidence_ids=["A2"],
                 reason="Reapproval is a counterexample to permanent cancellation.",
                 limit="It cannot establish the outcome without reapproval.")
        self.sources.write_text("source_id,excerpt\nA1,The project opened. A court set the approval aside.\n"
                                "A2,Cabinet renewed the approval.\n")
        full = {
            "en": dict(conclusion="The status and final outcome differ.",
                       headline_limit="Reversal is not permanent cancellation.", sections=[a, b]),
            "fr": dict(conclusion="Les résultats diffèrent.",
                       headline_limit="L’annulation n’est pas toujours définitive.",
                       sections=[b | {"line": 11}, a | {"line": 14}]),
        }

        def check(argument, pattern=None, rehash=True):
            record = self.record | {"argument": argument,
                                    "sha256": fingerprints(self.texts, self.lexicon, self.sources,
                                                           argument=argument if rehash else full)}
            self.review.write_text(json.dumps(record))
            if pattern:
                with self.assertRaisesRegex(ValueError, pattern):
                    verify(self.texts, self.lexicon, self.sources, self.review, require_argument=True)
            else:
                verify(self.texts, self.lexicon, self.sources, self.review, require_argument=True)

        check(full)
        for rows, pattern in (([a], "missing argument sections"),
                              ([a, a], "duplicate argument section"),
                              ([a, b | {"evidence_ids": ["unknown"]}], "known evidence IDs"),
                              ([a, b | {"limit": ""}], "argument limit"),
                              ([a, b | {"relationship": "supports"}], "agree on section")):
            with self.subTest(pattern=pattern):
                check(full | {"en": full["en"] | {"sections": rows}}, pattern)
        check(full | {"en": full["en"] | {"headline_limit": "Wrong scope."}}, "changed", rehash=False)
        self.sources.write_text("wrong,excerpt\nA1,The project opened.\n")
        check(full, "source_id and excerpt columns")
        self.sources.write_text("source_id,excerpt\n,The project opened.\n")
        check(full, "nonempty source_id and excerpt")

    def test_legacy_compatible_but_opt_in_requires_map(self):
        self.check()
        with self.assertRaisesRegex(ValueError, "Argument review"):
            verify(self.texts, self.lexicon, self.sources, self.review, require_argument=True)
