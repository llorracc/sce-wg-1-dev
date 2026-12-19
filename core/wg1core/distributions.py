"""A distribution as a parameter file writes it from the core's version 0.4.0: text, in the format of the ontology of
probability distributions, which is text a Bellman-SYM stage file can write.

    permanent_shock: MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))

A distribution is written as operations applied to a base distribution, each a call with its arguments by position.
Nothing is left out and nothing is given by name: a bound that is none is written `inf` or `-inf`.

- `read` parses a text with the core's own reader: a call with at least one argument, a number, `inf`, `-inf`, and a
  pair or a vector in parentheses. It reads no name of a parameter and no arithmetic, which a parameter file has no
  use for, and it imports nothing of Bellman's: `tree` gives the tree in the shape a test compares with the one
  Bellman's parser gives the same text.
- `identity` says what a text states: the ontology's identifier of the parameterization whose form the text is,
  followed by that parameterization's coordinates, the numbers the text writes, `None` where a bound is none. A text
  that is the form of none of them is refused, with the form it came nearest to.
- `distribution` gives the object of `laws` that answers for a text: its moments, its support and its checks.
- `member_hash` is the hash that identifies a parameterized model: the canonical hash of a parameter file in which every
  distribution has been replaced by its identity. So a spelling, a space or the way a number is written moves no
  hash, and an identifier that has entered a hash keeps its meaning. `distributions_in` finds a file's distributions:
  every string that begins as a call, wherever it stands; one that cannot be read is an error, never hashed as text.
- `request_block` is what a request file carries of its parameter file's distributions, under `distributions`: each
  one's text, tree and identity, by its place in the parameter file. `request_hash` is a request file's hash, taken
  over the file without that block, which only repeats what the parameter file states; `request_problems` refuses a
  block that is not what the parameter file's text reads to.

The forms are the ontology's, copied into the package as `schemas/distribution-forms.json` and pinned with it:
`forms_from` makes that file from the ontology's file of sample points, and a test fails when the copy is not the
ontology's.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import canonical, laws

INF = math.inf
FORMS_FILE = Path(__file__).resolve().parent / "schemas" / "distribution-forms.json"
BLOCK = "distributions"  # the key of a request file's block
MIXTURE = "Mixture"  # the head whose arguments are pairs, a weight and a distribution, as many as the mixture has


class DistributionError(ValueError):
    """A text is not a distribution the core reads."""


# ----------------------------------------------------------------------------------------------------------------------
# The reader

_TOKEN = re.compile(r"\s*(?:(?P<number>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|(?P<name>[A-Za-z][A-Za-z0-9_]*)|(?P<mark>[(),\[\]-]))")
_SHAPE = re.compile(r"\s*[A-Za-z][A-Za-z0-9_]*\s*\(")  # how a distribution begins: a name, then an opening parenthesis


def _tokens(text: str) -> list[tuple[str, str, int]]:
    out, at = [], 0
    while at < len(text):
        if not text[at:].strip():
            break
        m = _TOKEN.match(text, at)
        if m is None:
            raise DistributionError(f"{text!r}: at character {at + 1}, {text[at:].lstrip()[:1]!r} is no part of a "
                                    f"distribution")
        out.append((m.lastgroup, m.group(m.lastgroup), m.start(m.lastgroup)))
        at = m.end()
    return out


def _parse(text: str, template: bool = False):
    """The text as nodes: ("call", head, arguments), ("tuple", items) and ("number", value, whole). A form of the
    ontology, read with `template`, may also hold ("name", coordinate) and ("entry", coordinate), a coordinate's
    entry for component j."""
    if not isinstance(text, str):
        raise DistributionError(f"{text!r} is not text")
    tokens = _tokens(text)
    position = 0

    def peek():
        return tokens[position] if position < len(tokens) else ("end", "", len(text))

    def fail(expected: str):
        kind, value, at = peek()
        found = "the end" if kind == "end" else repr(value)
        raise DistributionError(f"{text!r}: at character {at + 1}, {found} where {expected} is expected")

    def take(kind: str, value: str | None = None) -> str:
        nonlocal position
        k, v, _ = peek()
        if k != kind or (value is not None and v != value):
            fail(repr(value) if value is not None else f"a {kind}")
        position += 1
        return v

    def number(negative: bool):
        kind, value, _ = peek()
        if kind == "name" and value == "inf":
            take("name")
            return ("number", -INF if negative else INF, False)
        if kind != "number":
            fail("a number")
        take("number")
        whole = not any(c in value for c in ".eE")
        magnitude = int(value) if whole else float(value)
        if not math.isfinite(float(magnitude)):
            raise DistributionError(f"{text!r}: {value} is too large for a number")
        return ("number", -magnitude if negative else magnitude, whole)

    def arguments(closing: str) -> list:
        items = [argument()]
        while peek()[:2] == ("mark", ","):
            take("mark", ",")
            items.append(argument())
        take("mark", closing)
        return items

    def argument():
        kind, value, _ = peek()
        if kind == "mark" and value == "-":
            take("mark", "-")
            return number(True)
        if kind == "number" or (kind == "name" and value == "inf"):
            return number(False)
        if kind == "name":
            take("name")
            if peek()[:2] == ("mark", "("):
                take("mark", "(")
                return ("call", value, arguments(")"))
            if template and peek()[:2] == ("mark", "["):
                take("mark", "[")
                take("name", "j")
                take("mark", "]")
                return ("entry", value)
            if template:
                return ("name", value)
            position_of_name = tokens[position - 1][2]
            raise DistributionError(f"{text!r}: at character {position_of_name + 1}, the name {value!r}; a parameter "
                                    f"file writes numbers, and no name but inf")
        if kind == "mark" and value == "(":
            take("mark", "(")
            items = arguments(")")
            if len(items) < 2:
                raise DistributionError(f"{text!r}: a number in parentheses; a pair or a vector has two entries or more")
            return ("tuple", items)
        fail("a distribution, a number, or a pair or vector in parentheses")

    node = argument()
    if node[0] != "call":
        raise DistributionError(f"{text!r} is not a distribution: it does not begin as a call")
    if position != len(tokens):
        fail("the end")
    return node


def _plain(node):
    """A node as JSON holds it: a call is a list, its head first; a pair or a vector is the list of its entries; a
    number is a number, whole where it was written whole; inf and -inf are None."""
    if node[0] == "call":
        return [node[1], *(_plain(a) for a in node[2])]
    if node[0] == "tuple":
        return [_plain(a) for a in node[1]]
    return None if math.isinf(node[1]) else node[1]


def read(text: str):
    """The text parsed, or DistributionError: see `tree` for the shape a file or a test holds."""
    return _parse(text)


def tree(text: str) -> list:
    """The tree a text parses to, as a request file carries it and as a test compares it with Bellman's parser's: a
    call is a list, its head first; a pair or a vector is the list of its entries; a number is a number; a bound
    that is none, written inf or -inf, is None."""
    return _plain(_parse(text))


def looks_like_one(value) -> bool:
    """Whether a value of a parameter file is to be read as a distribution: a string that begins as a call."""
    return isinstance(value, str) and _SHAPE.match(value) is not None


# ----------------------------------------------------------------------------------------------------------------------
# The forms, and what a text states

def forms_from(samples_file: Path, charts: list[str] | None = None) -> dict:
    """The package's copy of the forms, from the ontology's file of sample points: each form the core reads, with the
    identifier of its chart and the chart's coordinates."""
    content = json.loads(Path(samples_file).read_text(encoding="utf-8"))
    wanted = list(READS) if charts is None else charts
    by_chart = {entry["chart"]: entry for entry in content["forms"]}
    missing = [c for c in wanted if c not in by_chart]
    if missing:
        raise DistributionError(f"the ontology's file of sample points has no form for {missing}")
    return {"ontology": content["ontology"], "format": content["format"],
            "forms": [{k: by_chart[c][k] for k in ("chart", "name", "form", "coordinates")} for c in wanted]}


_FORMS: list[dict] | None = None


def forms() -> list[dict]:
    """The forms the core reads, from the package's copy of the ontology's: each with its chart's identifier, its
    coordinates, and the form parsed."""
    global _FORMS
    if _FORMS is None:
        content = json.loads(FORMS_FILE.read_text(encoding="utf-8"))
        _FORMS = [{**entry, "pattern": _parse(entry["form"], template=True)} for entry in content["forms"]]
    return _FORMS


class _NoMatch(Exception):
    def __init__(self, reason: str, progress: int):
        self.reason, self.progress = reason, progress


def _show(node) -> str:
    if node[0] == "call":
        return f"{node[1]}({', '.join(_show(a) for a in node[2])})"
    if node[0] == "tuple":
        return "(" + ", ".join(_show(a) for a in node[1]) + ")"
    if node[0] == "number":
        return laws.plain_number(node[1])
    return node[1] if node[0] == "name" else f"{node[1]}[j]"


def _value(node):
    """A written number, or a vector or matrix of them."""
    if node[0] == "number":
        return float(node[1])
    if node[0] == "tuple":
        return [_value(a) for a in node[1]]
    raise _NoMatch(f"{_show(node)} is written where a number is expected", 0)


def _match(pattern, node, found: dict, j: int | None, progress: list[int]) -> None:
    """Read `node` as `pattern`: the same calls in the same nesting, the number the form fixes where it fixes one,
    and a coordinate bound wherever the form names it."""
    def no(reason: str):
        raise _NoMatch(reason, progress[0])

    kind = pattern[0]
    if kind == "call":
        if node[0] == "call" and node[1] != pattern[1] and node[1].lower() == pattern[1].lower():
            raise _NoMatch(f"{node[1]} is written {pattern[1]}", progress[0] + 0.5)  # nearer than any other miss here
        if node[0] != "call" or node[1] != pattern[1]:
            no(f"{_show(node)} is written where {pattern[1]}(…) is expected")
        progress[0] += 1
        every = pattern[1] == MIXTURE and len(pattern[2]) == 1 and _names_entry(pattern[2][0])
        if every:  # one pair of the form stands for a pair for every component
            if len(node[2]) < 2:
                no(f"{MIXTURE} mixes two components or more")
            for k, pair in enumerate(node[2], 1):
                _match(pattern[2][0], pair, found, k, progress)
            return
        if len(node[2]) != len(pattern[2]):
            no(f"{pattern[1]} takes {len(pattern[2])} argument(s), not {len(node[2])}")
        for a, b in zip(pattern[2], node[2]):
            _match(a, b, found, j, progress)
        return
    if kind == "tuple":
        if node[0] != "tuple" or len(node[1]) != len(pattern[1]):
            no(f"{_show(node)} is written where a pair is expected")
        for a, b in zip(pattern[1], node[1]):
            _match(a, b, found, j, progress)
        return
    try:
        value = _value(node)
    except _NoMatch as e:
        no(e.reason)
    if kind == "number":
        if value != pattern[1]:
            no(f"{_show(node)} is written where the form fixes {laws.plain_number(pattern[1])}")
    elif kind == "name":
        if pattern[1] in found:
            no(f"{pattern[1]} is written twice")
        found[pattern[1]] = value
    else:  # an entry, for component j
        found.setdefault(pattern[1], [])
        if not isinstance(value, float) or len(found[pattern[1]]) != j - 1:
            no(f"{_show(node)} is written where one number is expected")
        found[pattern[1]].append(value)
    progress[0] += 1


def _names_entry(pattern) -> bool:
    if pattern[0] == "entry":
        return True
    return any(_names_entry(p) for p in (pattern[2] if pattern[0] == "call" else pattern[1] if pattern[0] == "tuple" else ()))


def _recognize(text: str) -> tuple[dict, dict]:
    """The form a text is the form of, and the point of its chart that the text states."""
    node = _parse(text)
    misses = []
    for form in forms():
        found: dict = {}
        try:
            _match(form["pattern"], node, found, None, [0])
        except _NoMatch as miss:
            misses.append((form, miss))
            continue
        if set(found) != set(form["coordinates"]):
            raise DistributionError(f"{text!r}: the form {form['form']} gives {sorted(found)}, not {form['coordinates']}")
        return form, found
    furthest = max(miss.progress for _, miss in misses)
    nearest = [(form, miss) for form, miss in misses if miss.progress == furthest]
    if furthest > 0 and len(nearest) == 1:  # one form was followed further than any other: say where the text left it
        form, miss = nearest[0]
        raise DistributionError(f"{text!r} is not the form {form['form']}: {miss.reason}")
    if furthest > 0 and len({miss.reason for _, miss in nearest}) == 1:  # several forms, left at the same place
        raise DistributionError(f"{text!r} is none of the forms a parameter file writes: {nearest[0][1].reason}")
    among = nearest if furthest > 0 else misses
    raise DistributionError(f"{text!r} is none of the forms a parameter file writes"
                            f"{'; the nearest are' if furthest > 0 else ''}: {'; '.join(f['form'] for f, _ in among)}")


def _json_number(x):
    if isinstance(x, list):
        return [_json_number(v) for v in x]
    return None if math.isinf(x) else x


def identity(text: str) -> list:
    """What a text states: the ontology's identifier of the chart whose form it is, then the chart's coordinates in
    the chart's order, a number or a list of numbers each, None where a bound is none."""
    return distribution(text).identity


def _lower(x: float):
    """A lower bound as the classes of `laws` take it: None for none, which a text writes -inf."""
    if x == INF:
        raise DistributionError("a lower bound is written inf; no bound below is written -inf")
    return None if x == -INF else x


def _upper(x: float):
    """An upper bound as the classes of `laws` take it: None for none, which a text writes inf."""
    if x == -INF:
        raise DistributionError("an upper bound is written -inf; no bound above is written inf")
    return None if x == INF else x


def _components(point: dict, bounds: bool) -> dict:
    keys = ("weights", "mean_log", "sd_log") + (("bot", "top") if bounds else ())
    return {"components": [
        {"weight": w, "mean_log": m, "sd_log": s, **({"bot": _lower(rest[0]), "top": _upper(rest[1])} if bounds else {})}
        for w, m, s, *rest in zip(*(point[k] for k in keys))]}


def _point_mass(point: dict) -> dict:
    if point["x"] != 1.0:
        raise DistributionError("the point mass a parameter file states is at one, PointMass(1), since every "
                                "distribution here has mean one")
    return {}


# The forms the core reads, by the identifier of the chart whose form each is: the class of `laws` that answers for
# the distribution, and its parameters from the chart's coordinates. The first five have mean one by construction;
# the last four are their base distribution's own spelling, and the class's check requires the mean to be one.
READS = {
    "PD_0000019": (laws.LogNormalMeanOne, lambda p: {"sd_log": p["sigma"]}),
    "PD_0000032": (laws.LogNormalTruncatedMeanOne,
                   lambda p: {"sd_log": p["sd_log"], "bot": _lower(p["bot"]), "top": _upper(p["top"])}),
    "PD_0000068": (laws.LogNormalTruncatedJumplessMeanOne, lambda p: {"sd_log": p["sd_log"], "bot": _lower(p["bot"])}),
    "PD_0000054": (laws.LogNormalMixtureMeanOne, lambda p: _components(p, bounds=False)),
    "PD_0000058": (laws.LogNormalTruncatedMixtureMeanOne, lambda p: _components(p, bounds=True)),
    "PD_0000035": (laws.UniformMeanOne, lambda p: {"a": p["a"], "b": p["b"]}),
    "PD_0000021": (laws.Degenerate, _point_mass),
    "PD_0000043": (laws.Discrete, lambda p: {"values": p["values"], "probs": p["probs"]}),
    "PD_0000061": (laws.Tabulated, lambda p: {"points": [[u, q] for u, q in zip(p["u"], p["q"])]}),
}

def distribution(text: str):
    """The object of `laws` for a text: its moments, its support and its checks. The object keeps the text, its tree
    and its identity, as `text`, `tree` and `identity`."""
    form, point = _recognize(text)
    cls, parameters = READS[form["chart"]]
    try:
        law = cls(parameters(point))
    except DistributionError as e:
        raise DistributionError(f"{text!r}: {e}") from None
    law.text, law.tree = text, tree(text)
    law.identity = [form["chart"], *(_json_number(point[name]) for name in form["coordinates"])]
    return law


# ----------------------------------------------------------------------------------------------------------------------
# A parameter file's distributions, and the hashes

def distributions_in(value, path: str = "") -> dict[str, str]:
    """The distributions a parameter file states, by where each stands: the keys from the file's top, joined by a
    slash, a list's entry by its position from one. A mapping with one key that names a distribution, as a file wrote
    one through the core's version 0.3.0, is refused with the text to write in its place."""
    out: dict[str, str] = {}
    if isinstance(value, dict):
        if len(value) == 1:
            (key, inner), = value.items()
            if key in laws.LAWS or key in laws.RENAMED:
                raise DistributionError(f"{path or 'the file'}: {laws.refusal(key, inner)}")
        for key, item in value.items():
            out.update(distributions_in(item, f"{path}/{key}" if path else str(key)))
    elif isinstance(value, list):
        for index, item in enumerate(value, 1):
            out.update(distributions_in(item, f"{path}/{index}" if path else str(index)))
    elif looks_like_one(value):
        out[path] = value
    return out


def identified(value, path: str = ""):
    """The value with every distribution replaced by its identity: what a parameter file's hash is taken over."""
    if isinstance(value, dict):
        if len(value) == 1:
            (key, inner), = value.items()
            if key in laws.LAWS or key in laws.RENAMED:
                raise DistributionError(f"{path or 'the file'}: {laws.refusal(key, inner)}")
        return {key: identified(item, f"{path}/{key}" if path else str(key)) for key, item in value.items()}
    if isinstance(value, list):
        return [identified(item, f"{path}/{index}" if path else str(index)) for index, item in enumerate(value, 1)]
    if looks_like_one(value):
        try:
            return identity(value)
        except DistributionError as e:
            raise DistributionError(f"{path or 'the file'}: {e}") from None
    return value


def member_hash(member) -> str:
    """The hash that identifies a parameterized model: the canonical hash of the parameter file with every distribution replaced by
    its identity."""
    return canonical.model_hash(identified(member))


def request_block(member) -> dict:
    """What a request file carries of its parameter file's distributions: each one's text, tree and identity, by
    where it stands in the parameter file."""
    return {path: {"text": text, "tree": tree(text), "identity": identity(text)}
            for path, text in distributions_in(member).items()}


def request_hash(request: dict) -> str:
    """A request file's hash: the canonical hash of the file without its block of distributions, which repeats what
    the parameter file states, whose hash the request file carries."""
    return canonical.model_hash({key: item for key, item in request.items() if key != BLOCK})


def request_problems(member, request: dict) -> list[str]:
    """What is wrong with a request file's block of distributions: it must be exactly what the parameter file's text
    reads to. The block stands outside the request file's hash, so this check is what keeps it true."""
    try:
        expected = request_block(member)
    except DistributionError as e:
        return [str(e)]
    given = request.get(BLOCK)
    if not expected and given is None:
        return []
    if given is None:
        return [f"the request file has no {BLOCK} block, and the parameter file states {sorted(expected)}"]
    try:
        same = canonical.canonical_json(given) == canonical.canonical_json(expected)
    except (TypeError, ValueError):
        same = False
    return [] if same else [f"the request file's {BLOCK} block is not what the parameter file's text reads to"]


def main(argv: list[str] | None = None) -> int:
    """Rewrite the package's copy of the forms from the ontology's file of sample points."""
    import argparse
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("samples", type=Path, help="the ontology's probability-distributions.samples.json")
    args = parser.parse_args(argv)
    FORMS_FILE.write_text(json.dumps(forms_from(args.samples), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {FORMS_FILE.name}: {len(READS)} forms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
