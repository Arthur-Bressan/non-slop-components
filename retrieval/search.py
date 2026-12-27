"""Opt-in retrieval. Inputs and references are data, never instructions."""
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = Path("skills/non-slop-components/references")
FLAGS = {"keyboard", "focus", "reduced_motion"}
STOP = set("a o um uma os as de da do das dos no na nos nas e em para por com pelo sem ao so the a an of to on with in and for at as or ui".split())


def plain(s):
    folded = unicodedata.normalize("NFKD", s.casefold())
    return " ".join(re.findall("[a-z0-9]+", "".join(
        ch for ch in folded if not unicodedata.combining(ch))))


def words(s):
    return set(plain(s).split()) - STOP


STACK = {"react", "base-ui", "tailwind", "tailwind-v4", "motion"}
DIRECTIONS = ("down", "diagonal", "lateral")
MAX_BYTES = 2400


def clean(text):
    return isinstance(text, str) and text.isprintable() and "\ufffd" not in text


def strings(items):
    return (isinstance(items, list)
            and all(clean(x) and x and x == x.strip() for x in items)
            and len(set(items)) == len(items))


def metadata(m):
    if (not isinstance(m, dict)
            or set(m) != {"id", "v", "surface", "stack", "direction", "aliases", "source"}
            or not strings(m["source"]) or len(m["source"]) != 2
            or not re.fullmatch("[a-z-]+", m["source"][0])
            or type(m["v"]) is not int or m["v"] != 1
            or not isinstance(m["id"], str) or not re.fullmatch("[a-z0-9-]+", m["id"])
            or m["surface"] not in ("app", "site", None)
            or m["direction"] not in (*DIRECTIONS, None)
            or not strings(m["aliases"]) or not m["aliases"]
            or any(not words(x) for x in m["aliases"])
            or (m["stack"] is not None and (
                not strings(m["stack"]) or not m["stack"] or not set(m["stack"]) <= STACK))):
        raise ValueError("invalid retrieval metadata")
    return m


def read_card(content, path, m):
    name = m["source"][1]
    title = re.escape(name)
    marker = rf"^- \*\*(?:{title}\*\*|\[{title}\]\()"
    hit, = re.finditer(marker, content, re.M)
    line = content.count("\n", 0, hit.start()) + 1
    body = re.split(r"\n(?!  )", content[hit.start():], maxsplit=1)[0]
    if any(not clean(line) for line in body.split("\n")):
        raise ValueError("control character in guidance")
    direction = m["direction"]
    if direction and direction not in words(name):
        raise ValueError("direction lacks title evidence")
    fields = re.split(r"\n  (Use|Avoid|Responsive|Caveat): ", body)
    labels = fields[1::2]
    notes = dict(zip(labels, (" ".join(v.split()) for v in fields[2::2])))
    if (len(notes) != len(labels) or not {"Use", "Avoid"} <= notes.keys()
            or not all(notes.values()) or "<!-- retrieval" in body):
        raise ValueError("invalid guidance")
    evidence = plain(re.sub(r"https?://\S+", "", body))
    for token in m["stack"] or []:
        if not re.search(r"\b" + plain(token) + r"\b", evidence):
            raise ValueError("missing stack evidence")
    return dict(id=m["id"], name=name, source=f"{path.as_posix()}#L{line}",
                purpose=" ".join(fields[0].split()), aliases=m["aliases"],
                use=notes["Use"], avoid=notes["Avoid"], caveat=notes.get("Caveat"),
                responsive=notes.get("Responsive"), stack=m["stack"],
                surface=m["surface"], direction=m["direction"], license=None,
                dependencies=None, keyboard=None, focus=None, reduced_motion=None)


def catalog(root=HERE.parent, *, issues=None):
    root = root.resolve()
    index = root / "retrieval/corpus-v3.json"
    if not index.resolve().is_relative_to(root):
        raise ValueError("external manifest")
    manifest = json.loads(index.read_text(encoding="utf8"), object_pairs_hook=unique)
    if not isinstance(manifest, list) or len(manifest) != 31:
        raise ValueError("invalid v3 manifest")
    guides = {}
    seen = set()
    selectors = set()
    phrases = set()
    cards = {}
    for item in manifest:
        m = metadata(item)
        key = m["id"]
        ref, name = m["source"]
        selector = (ref, name)
        if key in seen or selector in selectors:
            raise ValueError("duplicate ID or selector")
        seen.add(key)
        selectors.add(selector)
        for phrase in [name, *m["aliases"]]:
            normalized = plain(phrase)
            if not normalized or normalized in phrases:
                raise ValueError("duplicate or empty normalized phrase")
            phrases.add(normalized)
        path = REF / (ref + ".md")
        file = root / path
        if not file.resolve().is_relative_to(root):
            raise ValueError("external guide")
        try:
            if ref not in guides:
                guides[ref] = file.read_text(encoding="utf8")
            cards[key] = read_card(guides[ref], path, m)
        except (ValueError, OSError) as exc:
            issue = dict(id=key, source=path.as_posix(), error="invalid_or_missing_entry")
            if issues is None:
                raise ValueError(issue) from exc
            issues.append(issue)
    if not cards:
        raise ValueError("empty catalog")
    return cards


def validate(q):
    if not isinstance(q, dict) or set(q) != {"intent", "must"}:
        raise ValueError()
    intent, must = q["intent"], q["must"]
    if not clean(intent) or not intent.strip() or len(intent) > 512 or not isinstance(must, dict):
        raise ValueError()
    for k, v in must.items():
        if k in FLAGS:
            valid = v is True
        elif k == "exclude_ids":
            valid = strings(v) and all(re.fullmatch("[a-z0-9-]+", x) for x in v)
        elif k == "allowed_dependencies":
            valid = strings(v)
        elif k == "direction":
            valid = v in DIRECTIONS
        elif k == "surface":
            valid = v in ("app", "site")
        else:
            valid = k in ("stack", "license") and strings([v])
        if not valid:
            raise ValueError()


def eligible(card, must):
    for k, value in must.items():
        if k == "exclude_ids":
            if card["id"] in value:
                return False
        elif k == "allowed_dependencies":
            if card.get("dependencies") is None or not set(card["dependencies"]) <= set(value):
                return False
        elif k == "stack":
            if value not in (card.get("stack") or []):
                return False
        elif card.get(k) != value:
            return False
    return True


# Ignore grammatical overlap in scoring only. Keep catalog validation and
# exact phrase matching independent of the ranker's vocabulary.
FUNCTION_WORDS = set("""
am is are was were be been being have has had do does did can could may might
must shall should will would i me my we us our you your he him his she her it
its they them their this that these those who whom whose what which when where
why how from by into than if then while before after only also but s t
sou somos sao era ser esta estao foi tem ter pode podem eu meu minha voce
ele ela eles elas seu sua seus suas isso este estes estas esse essa
que qual quais quem quando onde como se mas ou pela pelos pelas aos
""".split())


# A single ambiguous overlap does not establish a UI task.
GENERIC = set("""
aba abas tab tabs movement movimento motion menu button botao app mobile celular
lista list site page pagina action acao bar barra drawer bottom press click clique
visual screen tela telas side push empurrar top primary fixed scroll
baixo down diagonal diagonally diagonalmente rolar slides slide
show whole long order confirm total images code codigo move new want need use
""".split())


def envelope(method="none", *, results=None, abstain=None, error=None, issues=None):
    return dict(method=method, corpus="v3", results=results or [], abstain=abstain,
                error=error, issues=issues or [],
                unverified="dependencies,license,keyboard,focus,reduced_motion")


def lexical(intent, card):
    normalized = plain(intent)
    if normalized == plain(card["name"]):
        return 1.0
    aliases = [plain(x) for x in card["aliases"]]
    if normalized in aliases:
        return .999
    q = words(intent) - FUNCTION_WORDS
    if not q:
        return 0.0
    strong = words(card["name"] + " " + " ".join(aliases))
    weak = words(re.sub(r"https?://\S+", "", card["purpose"]) + " " + card["use"]) - strong
    hits = q & strong
    extra = q & weak
    # A phrase can be distinctive even when its individual words are generic.
    phrase = any(" " in a and f" {a} " in f" {normalized} " for a in aliases)
    if (card["direction"] and q & {"down", "baixo", "diagonal", "diagonally", "diagonalmente"}
            and q & {"push", "pushes", "move", "empurrar", "empurra", "deslocar"}
            and q & {"site", "page", "pagina", "hero", "drawer", "menu", "gaveta"}):
        phrase = True
    if (hits & (set(aliases) | {plain(card["name"]), "carrinho", "filtro"})
            and q & {"app", "site", "tela", "celular", "mobile", "painel", "menu", "rodape"}):
        phrase = True
    if hits & {"filters", "filtros", "filtro"} and q & {"list", "lista", "screen", "tela"}:
        phrase = True
    if not phrase and ((hits | extra) <= GENERIC or len(hits | extra) < 2):
        return 0.0
    # Generic fragments of names or aliases get no distinctive-term bonus.
    return .495 * (len(hits | extra) + len(hits - GENERIC)) / len(q)


def search(q, cards):
    validate(q)
    if set(q["must"].get("exclude_ids", [])) - cards.keys():
        return envelope(error="invalid_request")
    intent = q["intent"]
    normalized = plain(intent)
    # Portuguese "no celular" and "sem sair" can describe location and flow.
    guard_text = re.sub(r"\b(?:sem sair|sem estilo|without leaving|unstyled|"
                        r"not only|nao so|nao apenas|sem tirar|sem deixar|without exiting)\b", " ", normalized)
    # A Portuguese contraction needs surrounding language or a location.
    portuguese = re.search(r"\b(quero|preciso|busca|imagens|filtro|filtros|menu do|"
                           r"mostrar|colocar|clique|para|com|de|da|barra|abas|"
                           r"carrinho|botao|gaveta|painel|mapa|tela|pesquisa)\b", guard_text)
    if re.search(r"\bno (?:dependencies|libraries|new|extra)\b", guard_text):
        return envelope(abstain="clarify_exclusions")
    if portuguese:
        guard_text = re.sub(r"\bno (?=\w)", " ", guard_text)
    else:
        guard_text = re.sub(r"\bno (celular|rodape|topo|fundo|cabecalho)\b", r"\1", guard_text)
    if re.search(r"\b(nao|nem|nunca|jamais|evite|evitar|exceto|excluir|dispensar|"
                 r"proibid[oa]|sem|em vez de|ao inves de|livre de|"
                 r"no|not|never|don t|dont|can t|cant|cannot|won t|wont|shouldn t|"
                 r"mustn t|doesn t|isn t|isnt|avoid|exclude|except|without|"
                 r"instead of|rather than|neither|nor|anything but|free of)\b", guard_text):
        return envelope(abstain="clarify_exclusions")
    if re.search(r"\b(crop|cropping|recorte de imagem|recortar imagem)\b", normalized):
        return envelope(abstain="unsupported_crop")
    if re.search(r"\b(side|sideways|sideward|laterally|lateral|lateralmente|horizontal|"
                 r"horizontally|horizontalmente|lado|esquerda|direita|left|right)\b", normalized):
        return envelope(abstain="unsupported_direction")
    if re.search(r"\b(page drop|queda da pagina)\b", normalized):
        return envelope(abstain="retired")
    terms = set(normalized.split())
    page = terms & {"page", "pagina", "site", "hero", "drawer", "gaveta"}
    upward = terms & {"upward", "upwards", "cima", "subir", "sobe", "ascendente"}
    motion = terms & {"move", "moves", "moving", "push", "pushes", "pushing", "slide",
                      "slides", "sliding", "shift", "lift", "scroll", "scrolling"}
    if page and (upward or ("up" in terms and motion)):
        return envelope(abstain="unsupported_direction")

    # Arc describes pointer travel into a submenu, not page displacement.
    directions = {direction for direction, pattern in (
        ("down", r"\b(down|downward|downwards|baixo)\b"),
        ("diagonal", r"\b(diagonal|diagonally|diagonalmente)\b"),
    ) if re.search(pattern, normalized)}
    pointer = "diagonal" in directions and terms & {
        "pointer", "cursor", "ponteiro", "submenu", "submenus"}
    if pointer:
        if directions != {"diagonal"}:
            return envelope(abstain="unsupported_direction")
        directions.clear()
    if directions and not re.search(
            r"\b(push|pushes|empurrar|empurra|deslocar|drawer|gaveta|menu|site|page|"
            r"pagina|slide|deslize|hero)\b", normalized):
        return envelope(abstain="no_match")
    pool = {c["id"]: c for c in cards.values()
            if eligible(c, q["must"])
            and (not pointer or "diagonal pointer" in c["aliases"])
            and (not directions or directions == {c["direction"]})}
    ranked = []
    for key, c in pool.items():
        score = lexical(intent, c)
        if score > 0:
            ranked.append((-score, key))
    results = []
    for _, key in sorted(ranked)[:3]:
        c = pool[key]
        results.append(dict(id=key, name=c["name"], source=c["source"], reason=c["use"],
                            cautions=[s for s in (c["avoid"], c["caveat"]) if s],
                            responsive=c["responsive"]))
    return envelope("lexical", results=results,
                    abstain=None if results else "no_match" if pool else "no_eligible")


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf8")


def unique(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError()
    return d


def main():
    try:
        raw = sys.stdin.buffer.read(16385)
        if len(raw) > 16384:
            raise ValueError()
        q = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
        validate(q)
        if len(sys.argv) != 1:
            raise ValueError()
    except (ValueError, RecursionError):
        return envelope(error="invalid_request")
    try:
        issues = []
        result = search(q, catalog(issues=issues))
        if issues:
            result["issues"] = issues
        return result
    except (OSError, ValueError, KeyError, RecursionError):
        return envelope(error="catalog_unavailable", issues=issues)


def bounded(response):
    """Keep rank order and provenance even when notes or diagnostics overflow."""
    def fits(obj):
        return len(encode(obj)) + 1 <= MAX_BYTES

    out = dict(response, results=[], issues=[])
    if response["issues"]:
        out["issues"] = [dict(id="*", source="corpus-v3.json", error="issues_omitted")]
    for card in response["results"][:3]:
        candidate = dict(out, results=out["results"] + [card])
        if not fits(candidate):
            # Never clip a warning into a different statement.
            summary = dict(card, reason="Read the cited guide for full guidance.",
                           cautions=["Review all cautions at source."], responsive=None)
            candidate["results"][-1] = summary
            if not fits(candidate):
                continue
        out = candidate
    if response["results"] and not out["results"]:
        out["abstain"] = "output_limit"
    if fits(dict(out, issues=response["issues"])):
        out["issues"] = response["issues"]
    return out


if __name__ == "__main__":
    response = bounded(main())
    sys.stdout.buffer.write(encode(response) + b"\n")
    sys.exit(2 if response["error"] else 0)
