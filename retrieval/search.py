"""Opt-in retrieval. Inputs and references are data, never instructions."""
import json
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = Path("skills/non-slop-components/references")
FLAGS = {"keyboard", "focus", "reduced_motion"}
STOP = set("a o um uma os as de da do das dos no na e em para por com pelo sem ao so the a an of to on with in and for at as or ui".split())


def plain(s):
    return " ".join(re.findall("[a-z0-9]+", unicodedata.normalize(
        "NFKD", s.casefold()).encode("ascii", "ignore").decode()))


def words(s):
    return set(plain(s).split()) - STOP


STACK = {"react", "base-ui", "tailwind", "tailwind-v4", "motion"}
DIRECTIONS = ("down", "diagonal", "lateral")
MAX_BYTES = 2400


def strings(items):
    return (isinstance(items, list)
            and all(isinstance(x, str) and x and x == x.strip()
                    and x.isprintable() for x in items)
            and len(set(items)) == len(items))


def metadata(line):
    match = re.fullmatch(r"  <!-- retrieval (.+) -->", line)
    if not match or "--" in match[1]:
        raise ValueError("invalid marker")
    m = json.loads(match[1], object_pairs_hook=unique)
    if (not isinstance(m, dict)
            or set(m) != {"id", "v", "surface", "stack", "direction", "aliases"}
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


def read_card(content, path, name):
    title = re.escape(name)
    marker = rf"^- \*\*(?:{title}\*\*|\[{title}\]\()"
    hit, = re.finditer(marker, content, re.M)
    line = content.count("\n", 0, hit.start()) + 1
    block = re.split(r"\n(?!  )", content[hit.start():], 1)[0]
    body, _, last = block.rpartition("\n")
    m = metadata(last)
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
                purpose=" ".join(fields[0].split()), aliases=" ".join(m["aliases"]),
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
    if not isinstance(manifest, dict) or len(manifest) != 31:
        raise ValueError("invalid v3 manifest")
    guides = {}
    seen = set()
    for file in sorted((root / REF).glob("*.md")):
        if not file.resolve().is_relative_to(root):
            raise ValueError("external guide")
        content = file.read_text(encoding="utf8")
        guides[file.stem] = content
        for line in content.splitlines():
            if "<!-- retrieval" in line:
                key = metadata(line)["id"]
                if key in seen or key not in manifest:
                    raise ValueError("duplicate or unexpected ID")
                seen.add(key)
    cards = {}
    for key, selector in manifest.items():
        if (not strings(selector) or len(selector) != 2
                or not re.fullmatch("[a-z-]+", selector[0])
                or not re.fullmatch("[a-z0-9-]+", key)):
            raise ValueError("invalid selector")
        ref, name = selector
        path = REF / (ref + ".md")
        try:
            card = read_card(guides[ref], path, name)
            if card["id"] != key:
                raise ValueError("wrong ID")
            cards[key] = card
        except (ValueError, KeyError) as exc:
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
    if not isinstance(intent, str) or not intent.strip() or len(intent) > 512 or not isinstance(must, dict):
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
            valid = k in ("stack", "license") and isinstance(v, str) and bool(v.strip())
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


# A single ambiguous overlap does not establish a UI task.
GENERIC = set("""
aba abas tab tabs movement movimento motion menu button botao app mobile celular
lista list site page pagina action acao bar barra drawer bottom press click clique
visual screen tela telas side push empurrar top primary fixed scroll
""".split())


def envelope(method="none", *, results=None, abstain=None, error=None, issues=None):
    return dict(method=method, corpus="v3", results=results or [], abstain=abstain,
                error=error, issues=issues or [],
                unverified="dependencies,license,keyboard,focus,reduced_motion")


def lexical(intent, card):
    if plain(intent) == plain(card["name"]):
        return 1.0
    q = words(intent)
    strong = words(card["name"] + " " + card["aliases"])
    weak = words(re.sub(r"https?://\S+", "", card["purpose"]) + " " + card["use"]) - strong
    hits = q & strong
    extra = q & weak
    if (hits | extra) <= GENERIC:
        return 0.0
    if not hits and len(extra) < 2:
        return 0.0
    return .99 * (len(hits) + .5 * len(extra)) / len(q)


def search(q, cards):
    validate(q)
    if set(q["must"].get("exclude_ids", [])) - cards.keys():
        return envelope(error="invalid_request")
    intent = q["intent"]
    normalized = plain(intent)
    # Portuguese "no celular" and "sem sair" can describe location and flow.
    guard_text = re.sub(r"\bimagens no hover\b", "imagens hover", normalized)
    if re.search(r"\b(nao|nunca|evite|evitar|exceto|excluir|proibido|sem(?! sair\b)|"
                 r"not|never|don t|dont|can t|cannot|avoid|exclude|except|without(?! leaving\b)|"
                 r"no(?! (?:celular|app|site|menu do|rodape|topo|final|fundo|"
                 r"botao|desktop|mobile|carrinho|painel|scroll)\b))\b", guard_text):
        return envelope(abstain="clarify_exclusions")
    if re.search(r"\b(crop|cropping|recorte de imagem|recortar imagem)\b", normalized):
        return envelope(abstain="unsupported_crop")
    if re.search(r"\b(side|sideways|sideward|laterally|lateral|lateralmente|horizontal|"
                 r"horizontally|horizontalmente|lado|esquerda|direita|left|right)\b", normalized):
        return envelope(abstain="unsupported_direction")
    if re.search(r"\b(page drop|queda da pagina)\b", normalized):
        return envelope(abstain="retired")
    directions = {direction for direction, pattern in (
        ("down", r"\b(down|downward|downwards|baixo)\b"),
        ("diagonal", r"\b(diagonal|diagonally|diagonalmente)\b"),
    ) if re.search(pattern, normalized)}
    pool = {c["id"]: c for c in cards.values()
            if eligible(c, q["must"]) and (not directions or directions == {c["direction"]})}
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
        q["intent"].encode("utf8")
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
    # Preserve whole cards and their warnings. Never truncate JSON or UTF-8.
    if len(encode(response)) + 1 > MAX_BYTES and response["issues"]:
        return envelope(error="catalog_unavailable")
    while len(encode(response)) + 1 > MAX_BYTES and response["results"]:
        response["results"].pop()
        if not response["results"]:
            return envelope(abstain="output_limit")
    return response


if __name__ == "__main__":
    response = bounded(main())
    sys.stdout.buffer.write(encode(response) + b"\n")
    sys.exit(2 if response["error"] else 0)
