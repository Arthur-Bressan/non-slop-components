import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import search as s


NON_UI = (
    "My wicker basket has fruit", "Basket has apples", "Where is my picnic basket?",
    "from zero", "when it appears", "Is a tab broken on this soda can?",
    "This menu is printed on paper", "What is a tab?", "Remove a tab from a can",
    "A menu and its prices", "When has it rained?", "Which of these is broken?",
    "Does this have a label?", "Where are the paper tabs?", "What can it do?",
    "Sincronizar legendas de vídeo com ícones", "Icones bizantinos e legendas de museu",
    "Sincronizar legenda de vídeo com ícone", "Ícone bizantino e legenda de museu",
    "Qual é a legenda deste filme?", "Onde estão as cestas de frutas?",
)


class TestSearch(unittest.TestCase):
    def setUp(self):
        self.cards = s.catalog()
        self.q = {"intent": "ação fixa", "must": {"surface": "app"}}

    def test_non_ui_abstentions(self):
        for text in NON_UI:
            with self.subTest(text=text):
                answer = s.search(dict(intent=text, must={}), self.cards)
                self.assertEqual((answer["results"], answer["abstain"]), ([], "no_match"))

    def test_ambiguous_terms_are_not_translations(self):
        for text in ("basket cart", "ícones icons", "legendas labels", "Basket items",
                     "Ocultar legenda manter ícone", "Ocultar legendas manter ícones",
                     "Manter icone e esconder legenda ao rolar",
                     "Manter ícones e esconder legendas ao rolar"):
            with self.subTest(text=text):
                answer = s.search(dict(intent=text, must={}), self.cards)
                self.assertEqual((answer["results"], answer["abstain"]), ([], "no_match"))

    def test_distinct_evidence_and_ranking(self):
        for text, key in (("Cart items", "bag"), ("Cart cart items", "bag"),
                          ("Where are the cart items?", "bag"),
                          ("Encolher ao rolar e esconder legenda do ícone", "shrink"),
                          ("Encolher ao rolar e esconder legendas dos ícones", "shrink")):
            with self.subTest(text=text):
                answer = s.search(dict(intent=text, must={}), self.cards)
                self.assertEqual([r["id"] for r in answer["results"]], [key])
                self.assertIsNone(answer["abstain"])
        bag = self.cards["bag"]
        for text in ("cart cart items", "Where are the cart items?", "cart items it has"):
            self.assertEqual(s.lexical(text, bag), s.lexical("cart items", bag))
        self.assertEqual(s.lexical("cart cart", bag), 0)
        ranked = s.search(dict(intent="Swipe tabs with cart items", must={}), self.cards)
        self.assertEqual([r["id"] for r in ranked["results"]], ["variants", "bag"])

    def test_function_only_alias(self):
        card = dict(self.cards["bag"], aliases=["it is"])
        self.assertEqual(s.lexical("it is", card), .999)
        self.assertEqual(s.lexical("where it is", card), 0)

    def test_generic_alias_fragment_has_no_title_bonus(self):
        text = "Recover space in a long list while keeping icons visible"
        results = s.search(dict(intent=text, must={}), self.cards)["results"]
        self.assertEqual([r["id"] for r in results], ["shrink", "variants"])
        card = self.cards["shrink"]
        with_long = dict(card, aliases=card["aliases"] + ["long press"])
        self.assertEqual(s.lexical(text, card), s.lexical(text, with_long))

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

    def test_upward_page_motion(self):
        for text in ("deslocar página para cima", "empurrar o site pra cima",
                     "subir a página com o menu", "push the page up",
                     "move the site upwards", "upward page push", "push the hero up",
                     "push-down drawer moving the page upwards",
                     "deslocar hero e página para cima"):
            with self.subTest(text=text):
                answer = s.search(dict(intent=text, must={}), self.cards)
                self.assertEqual(answer["abstain"], "unsupported_direction")
                self.assertFalse(answer["results"])
        for text, key in (("deslocar página para baixo", "down"),
                          ("push the page down", "down"),
                          ("move the page diagonally", "diagonal"),
                          ("sign up verification code", "coss")):
            with self.subTest(text=text):
                answer = s.search(dict(intent=text, must={}), self.cards)
                self.assertEqual(answer["results"][0]["id"], key)

    def test_submenu_pointer(self):
        for text in ("diagonal pointer", "diagonal pointer in submenu",
                     "submenu com ponteiro diagonal", "move pointer diagonally into submenu"):
            with self.subTest(text=text):
                answer = s.search(dict(intent=text, must={"stack": "react"}), self.cards)
                self.assertEqual([c["id"] for c in answer["results"]], ["arc"])
                for must in ({"exclude_ids": ["arc"]}, {"surface": "site"},
                             {"direction": "diagonal"}, {"stack": "vue"}):
                    self.assertFalse(s.search(dict(intent=text, must=must), self.cards)["results"])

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

    def test_all_aliases(self):
        for key, card in self.cards.items():
            for alias in card["aliases"]:
                with self.subTest(alias=alias):
                    answer = s.search(dict(intent=alias, must={}), self.cards)
                    self.assertEqual(answer["results"][0]["id"], key)

    def test_adversarial_pairs(self):
        pairs = [
            ("diagonal pointer", "arc", "diagonal de um quadrado"),
            ("Empurrar a página para baixo", "down", "rolar para baixo"),
            ("push the page down", "down", "scroll down the page"),
            ("barra de abas no celular", "tabs", "no tabs in this app"),
            ("clique em botão na tela", "press", "not a button press"),
            ("atalhos nas abas", "variants", "abas de um fichário"),
            ("busca inferior nos celulares", "search", "sem busca inferior"),
            ("primitivos sem estilo", "base", "anything but Base UI"),
            ("menu com imagens no hover", "morph", "menu sem imagens no hover"),
            ("filtro no celular", "sheet", "filtro no celular, mas não bottom sheet"),
            ("filters without leaving the list", "sheet", "no filters in this app"),
            ("no rodapé quero carrinho", "bag", "carrinho de brinquedo"),
            ("mapa no app", "map", "mapa de constelações"),
            ("not only verification code", "coss", "use a password instead of verification code"),
            ("scroll em lista longa", "shrink", "scroll down"),
            ("Motion Primitives", "motion", "mustn’t use Motion Primitives"),
        ]
        for yes, key, no in pairs:
            with self.subTest(yes=yes, no=no):
                good = s.search(dict(intent=yes, must={}), self.cards)
                self.assertEqual([x["id"] for x in good["results"]][:1], [key])
                self.assertFalse(s.search(dict(intent=no, must={}), self.cards)["results"])

    def test_cli_regressions(self):
        for intent, key in (("diagonal pointer", "arc"), ("rolar para baixo", None),
                            ("deslocar página para cima", None), ("push the page up", None),
                            ("barra de abas no celular", "tabs"), ("no bottom sheet", None)):
            raw = s.encode(dict(intent=intent, must={}))
            data = subprocess.run([sys.executable, "-B", s.HERE / "search.py"],
                                  input=raw, capture_output=True, check=True).stdout
            result = json.loads(data)
            self.assertEqual(set(result), set(s.envelope()))
            self.assertEqual([r["id"] for r in result["results"]][:1], [key] if key else [])
            self.assertLessEqual(len(data), 2400)

    def test_unicode(self):
        for char in ("\0", "\t", "\n", "\u202e", "\u200b", "\ud800", "\ufffd"):
            for q in (dict(intent="Arc" + char, must={}),
                      dict(intent="Arc", must={"stack": "react" + char}),
                      dict(intent="Arc", must={"allowed_dependencies": ["x" + char]})):
                with self.assertRaises(ValueError):
                    s.validate(q)
        q = dict(intent="ac\u0327a\u0303o fixa", must={})
        self.assertEqual(s.search(q, self.cards)["results"][0]["id"], "pin")

    def test_metadata(self):
        base = dict(v=1, id="pin", aliases=["confirmar"], direction=None,
                    stack=None, surface="app", source=["navigation", "Title"])
        for change in (dict(v=True), dict(v=2), dict(extra=True), dict(id="../pin"),
                       dict(aliases=[]), dict(stack=["react", "react"]), dict(stack=["bogus"]),
                       dict(source=["../bad", "title"]), dict(aliases=["x\u200b"]),
                       dict(direction="unknown"), dict(surface="any"), dict(aliases=[" "])):
            with self.assertRaises(ValueError):
                s.metadata(dict(base, **change))
        with self.assertRaises(ValueError):
            json.loads(json.dumps(base)[:-1] + ',"id":"pin"}', object_pairs_hook=s.unique)

    def test_wire_limits(self):
        for raw in (b"{" * 16385, b"\xff", b'{"intent":"x","must":{},"must":{}}',
                    b'{"intent":"x","must":{"exclude_ids":["typo"]}}'):
            proc = subprocess.run([sys.executable, "-B", s.HERE / "search.py"],
                                  input=raw, capture_output=True)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(json.loads(proc.stdout), s.envelope(error="invalid_request"))
        cards = {k: dict(self.cards["pin"], id=k, use="á" * 600) for k in "abc"}
        response = s.bounded(s.search(self.q, cards))
        self.assertEqual(response["results"][0]["id"], "a")
        self.assertLessEqual(len(s.encode(response)) + 1, 2400)
        cards["a"]["use"] *= 3
        raw = s.search(self.q, cards)
        raw["issues"] = [dict(id="x" * 3000)]
        bounded = s.bounded(raw)
        self.assertEqual(bounded["results"][0]["id"], "a")
        self.assertEqual(bounded["results"][0]["source"], cards["a"]["source"])
        self.assertTrue(bounded["issues"])
        self.assertLessEqual(len(s.encode(bounded)) + 1, 2400)
        raw["results"][0]["source"] = "z" * 3000
        self.assertEqual(s.bounded(raw)["results"][0]["id"], "b")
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
            for field, value in (("direction", "down"), ("stack", ["react"]),
                                 ("aliases", ["mápá"]), ("id", "arc")):
                rows = json.loads(original)
                rows[0][field] = value
                table.write_text(json.dumps(rows), encoding="utf8")
                with self.assertRaises(ValueError):
                    s.catalog(root)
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
