"""An experiment on a COPY of Bellman's public grammar (econ-ark/bellman at d0aef6b): change the rule for a call so that
it admits named arguments and an empty argument list, build the parser with the package's own strictness check, and see
what parses. Parse only: nothing is lowered or elaborated, and nothing of Bellman's is modified."""
import pathlib
import sys

from lark import Lark
from lark.exceptions import LarkError

import bellman.syntax.parse as P

grammar = P._GRAMMAR.read_text()
OLD = '    | identifier "(" expression{identifier} ("," expression{identifier})* ")" -> call\n'
assert grammar.count(OLD) == 1, grammar.count(OLD)
NEW = ('    | identifier "(" ")" -> call\n'
       '    | identifier "(" _call_arguments{identifier} ")" -> call\n')
RULES = ('\n// (experiment) the arguments of a call: expressions by position, or named, `bot=-3`\n'
         '_call_arguments{identifier}: call_argument{identifier} ("," call_argument{identifier})*\n'
         '?call_argument{identifier}: expression{identifier}\n'
         '    | plain_name "=" expression{identifier} -> named_argument\n')
patched = grammar.replace(OLD, NEW) + RULES


def build(text, strict):
    return Lark(text, parser="lalr", lexer="contextual", strict=strict, maybe_placeholders=True,
                propagate_positions=True, postlex=P.NewlinesInsideBrackets())


for label, text in (("the grammar as published", grammar), ("with the changed rule for a call", patched)):
    try:
        build(text, strict=True)
        print(f"strict build, {label}: no parser-table conflict and no lexer collision")
    except Exception as e:  # lark raises GrammarError on a conflict
        print(f"strict build, {label}: REFUSED: {type(e).__name__}: {str(e)[:600]}")

try:
    old, new = build(grammar, strict=False), build(patched, strict=False)
except Exception as e:
    print("cannot build:", type(e).__name__, str(e)[:400])
    sys.exit(0)

NEW_FORMS = [
    "ψ ~ MeanOne(Truncated(LogNormal(), bot=-3, top=3), sd_log=0.1)",
    "ψ ~ MeanOne(Jumpless(Truncated(LogNormal(), bot=bot_ψ)), sd_log=s_ψ)",
    "ξ ~ Mixture((p_zero, 0), (1 - p_zero, Truncated(LogNormal(), bot=-3, top=3, sd_log=s_θ, mean=ξ_scale)))",
    "ψ ~ Truncated(LogNormal(μ_ψ, s_ψ), ψ_min, ψ_max)",
    "ψ ~ LogNormal()",
    "y(_age) ~ Truncated(N(_age, 1), bot=-3)",
    "x = f(a, b=2*c + 1)",
]
for text in NEW_FORMS:
    for label, parser in (("published", old), ("changed", new)):
        try:
            tree = parser.parse(text + "\n")
            calls = [t for t in tree.iter_subtrees() if t.data == "call"]
            named = [t for t in tree.iter_subtrees() if t.data == "named_argument"]
            print(f"  {label:9s} parses   ({len(calls)} calls, {len(named)} named arguments): {text}")
        except LarkError as e:
            print(f"  {label:9s} REFUSES  ({type(e).__name__}): {text}")

# Forms that should stay refused, or that need a rule after parsing.
for text in ["ψ ~ LogNormal(, 1)", "ψ ~ Truncated(LogNormal(0, 1), bot=-3, 3)", "ψ ~ Truncated(LogNormal(0, 1), bot=)",
             "ψ ~ Truncated(LogNormal(0, 1), bot=-3, bot=-2)"]:
    try:
        new.parse(text + "\n")
        print(f"  changed   parses  : {text}   <- to be refused, if at all, after parsing")
    except LarkError as e:
        print(f"  changed   REFUSES : {text}")

# Every stage and methods file of the public repository: same tree under both grammars?
root = pathlib.Path(sys.argv[1])
files = sorted(p for p in root.rglob("*.bl") if "/build/" not in str(p))
same = differ = refused_both = refused_one = 0
for path in files:
    text = path.read_text(encoding="utf-8")
    results = []
    for parser in (old, new):
        try:
            results.append(parser.parse(text))
        except LarkError:
            results.append(None)
    a, b = results
    if a is None and b is None:
        refused_both += 1
    elif a is None or b is None:
        refused_one += 1
        print("    differs in acceptance:", path.relative_to(root))
    elif a == b:
        same += 1
    else:
        differ += 1
        print("    tree differs:", path.relative_to(root))
print(f"{len(files)} .bl files of the public repository: {same} give the same tree under both grammars, {differ} a different "
      f"tree, {refused_one} accepted by one only, {refused_both} refused by both (texts the language's own parser refuses)")
