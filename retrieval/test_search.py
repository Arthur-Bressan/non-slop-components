import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import search as s


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.cards = s.catalog()
        self.q = {"intent": "ação fixa", "must": {"surface": "app"}}

    def test_sources(self):
        self.assertEqual(len(self.cards), 31)
        for c in self.cards.values():
            path, line = c["source"].split("#L")
            lines = (s.HERE.parent / path).read_text(encoding="utf8").splitlines()
            self.assertIn(c["name"], lines[int(line)-1])

    def test_contract(self):
        for must in ({"exclude_ids": "morph"}, {"exclude_ids": [""]}, {"focus": False}, {"stack": []}, {"allowed_dependencies": "none"},
                     {"surface": "foo"}, {"license": True}, {"other": True}, None):
            with self.assertRaises(ValueError):
                s.validate(dict(self.q, must=must))
        for q in ({}, [], dict(self.q, intent=" "), dict(self.q, log=True)):
            with self.assertRaises(ValueError):
                s.validate(q)
        with self.assertRaises(ValueError):
            json.loads('{"must":{},"must":{}}', object_pairs_hook=s.unique)

    def test_filters(self):
        for k, value in dict(keyboard=True, focus=True, reduced_motion=True,
                             allowed_dependencies=[], license="MIT", stack="vue").items():
            self.assertFalse(s.search(dict(self.q, must={k: value}), self.cards)["results"])
        self.assertTrue(s.eligible({"dependencies": []}, {"allowed_dependencies": []}))
        self.assertFalse(s.eligible({"dependencies": ["x"]}, {"allowed_dependencies": []}))
        self.assertTrue(s.eligible(self.cards["base"], {"stack": "react"}))

    def test_order_and_limit(self):
        cards = {k: dict(self.cards["pin"], id=k) for k in "dcba"}
        cards["extra"] = cards["a"]
        got = s.search(self.q, cards)
        self.assertEqual([r["id"] for r in got["results"]], list("abc"))
        self.assertEqual(got, s.search(self.q, dict(reversed(cards.items()))))
        self.assertEqual(s.search(dict(self.q, intent="xyzzy"), cards)["abstain"], "no_match")

    def test_before_ranking(self):
        with patch.object(s, "lexical", side_effect=AssertionError):
            self.assertEqual(s.search(dict(self.q, must={"license": "MIT"}),
                                      self.cards)["abstain"], "no_eligible")

    def test_offline(self):
        with patch("socket.socket", side_effect=AssertionError), patch(
                "socket.getaddrinfo", side_effect=AssertionError), patch(
                "subprocess.Popen", side_effect=AssertionError):
            first = s.search(self.q, s.catalog())
            self.assertEqual(first["results"][0]["id"], "pin")
            self.assertEqual(first, s.search(dict(self.q, intent="acao fixa"), s.catalog()))

    def test_labels(self):
        for line in (s.HERE / "gold-v3.jsonl").read_text(encoding="utf8").splitlines():
            case = json.loads(line)
            if case["allowed"] is not None:
                actual = {k for k, c in self.cards.items() if s.eligible(c, case["must"])}
                self.assertEqual(actual, set(case["allowed"]), case["must"])
            if case["split"] == "regression":
                result = s.search({k: case[k] for k in ("intent", "must")}, self.cards)
                ids = [c["id"] for c in result["results"]]
                if case["kind"] == "exclude":
                    self.assertNotIn("morph", ids)
                else:
                    self.assertEqual(ids[:1], [case["gold"]] if case["gold"] else [])

    def test_neon_pairs(self):
        for line in (s.HERE / "gold-v3.jsonl").read_text(encoding="utf8").splitlines():
            case = json.loads(line)
            if case["split"] != "neon":
                continue
            with self.subTest(intent=case["intent"], must=case["must"]):
                result = s.search({k: case[k] for k in ("intent", "must")}, self.cards)
                ids = [c["id"] for c in result["results"]]
                self.assertEqual(ids[:1], [case["gold"]] if case["gold"] else [])
                if case["must"]:
                    self.assertEqual(result["abstain"], "no_eligible")

    def test_envelope(self):
        keys = {"method", "corpus", "results", "abstain", "error", "issues", "unverified"}
        for intent in ("tabs", "motion", "sem hover", "no new dependencies",
                       "no hover", "without motion", "crop editor", "xyzzy"):
            r = s.search(dict(intent=intent, must={}), self.cards)
            self.assertEqual(set(r), keys)
            self.assertFalse(r["results"], intent)
            self.assertTrue(r["abstain"])
            self.assertIsNone(r["error"])
        bad = subprocess.run([sys.executable, "-B", s.HERE / "search.py"],
                             input=b"{}", capture_output=True)
        self.assertEqual(bad.returncode, 2)
        self.assertEqual(set(json.loads(bad.stdout)), keys)

    def test_current_corpus(self):
        nav = (s.HERE.parent / s.REF / "navigation.md").read_text(encoding="utf8")
        self.assertNotIn("**Side push**", nav)
        self.assertNotIn("**Page drop**", nav)
        for key, c in self.cards.items():
            response = s.search({"intent": c["name"], "must": {}}, self.cards)
            self.assertEqual(response["results"][0]["id"], key)

    def test_direction(self):
        for text in ("Empurrar o site para o lado", "Push the page sideways",
                     "slide the hero left", "gaveta lateral", "Side push", "Page drop"):
            self.assertFalse(s.search(dict(intent=text, must={}), self.cards)["results"], text)
        for text in ("Empurrar o site para baixo", "Push the site down"):
            answer = s.search(dict(intent=text, must={}), self.cards)
            self.assertEqual([r["id"] for r in answer["results"]], ["down"])
        for direction in ("lateral", "diagonal"):
            query = dict(intent="Push-down drawer", must={"direction": direction})
            self.assertEqual(s.search(query, self.cards)["abstain"], "no_eligible")

    def test_ambiguous(self):
        for text in ("não quero filtro no celular", "evitar carrinho", "no drawer",
                     "don’t use Base UI", "without Motion Primitives", "no new libraries",
                     "tabs button mobile", "menu barra app", "motion sensor click",
                     "movimento de botão", "click button", "aba de violão"):
            answer = s.search(dict(intent=text, must={}), self.cards)
            self.assertFalse(answer["results"], text)
        for text in ("filtro no celular sem sair da lista", "filters without leaving the list"):
            self.assertEqual(s.search(dict(intent=text, must={}), self.cards)["results"][0]["id"],
                             "sheet")

    def test_metadata(self):
        base = dict(v=1, id="pin", aliases=["confirmar"], direction=None,
                    stack=None, surface="app")
        for change in (dict(v=True), dict(v=2), dict(extra=True), dict(id="../pin"),
                       dict(aliases=[]), dict(stack=["react", "react"]), dict(stack=["bogus"]),
                       dict(direction="unknown"), dict(surface="any"), dict(aliases=[" "])):
            with self.assertRaises(ValueError):
                s.metadata("  <!-- retrieval " + json.dumps(dict(base, **change)) + " -->")
        with self.assertRaises(ValueError):
            s.metadata("  <!-- retrieval " + json.dumps(base)[:-1] + ',"id":"pin"} -->')

    def test_wire_limits(self):
        for raw in (b"{" * 16385, b"\xff", b'{"intent":"x","must":{},"must":{}}',
                    b'{"intent":"x","must":{"exclude_ids":["typo"]}}'):
            proc = subprocess.run([sys.executable, "-B", s.HERE / "search.py"],
                                  input=raw, capture_output=True)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout), s.envelope(error="invalid_request"))
        cards = {k: dict(self.cards["pin"], id=k, use="á" * 600) for k in "abc"}
        response = s.bounded(s.search(self.q, cards))
        self.assertEqual(len(response["results"]), 1)
        self.assertLessEqual(len(s.encode(response)) + 1, 2400)
        cards["a"]["use"] *= 3
        self.assertEqual(s.bounded(s.search(self.q, cards))["abstain"], "output_limit")
        response = s.bounded(s.envelope(issues=[{"id": "a" * 3000}]))
        self.assertLessEqual(len(s.encode(response)) + 1, 2400)

    def test_portable(self):
        with tempfile.TemporaryDirectory(prefix="busca á ") as folder:
            root = Path(folder)
            for src in [s.HERE / "corpus-v3.json", s.HERE / "search.py",
                        *(s.HERE.parent / s.REF).glob("*.md")]:
                dst = root / src.relative_to(s.HERE.parent)
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(src.read_text(encoding="utf8").replace("\n", "\r\n").encode())
            def query():
                return subprocess.run([sys.executable, "-B", root / "retrieval/search.py"],
                                      input=s.encode(self.q), capture_output=True)
            self.assertEqual(json.loads(query().stdout), s.search(self.q, self.cards))
            table = root / "retrieval/corpus-v3.json"
            original = table.read_text(encoding="utf8")
            table.write_text(original.replace(
                "Morphing menu", "Missing"), encoding="utf8")
            with self.assertRaisesRegex(ValueError, "morph"):
                s.catalog(root)
            partial = json.loads(query().stdout)
            self.assertEqual(partial["issues"][0]["id"], "morph")
            self.assertEqual(partial["results"][0]["id"], "pin")
            (root / s.REF / "primitives.md").unlink()
            partial = json.loads(query().stdout)
            self.assertEqual({i["id"] for i in partial["issues"]}, {"morph", "base", "dice", "map"})
            self.assertEqual(partial["results"][0]["id"], "pin")
            with table.open("a", encoding="utf8") as out:
                out.write(table.read_text(encoding="utf8").splitlines()[4] + "\n")
            self.assertEqual(json.loads(query().stdout)["error"], "catalog_unavailable")


if __name__ == "__main__":
    unittest.main()
