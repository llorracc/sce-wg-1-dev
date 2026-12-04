"""Which spellings of a distribution stated by its result's numbers does Bellman's EXISTING grammar parse? Parse only, with the public package at
d0aef6b and its own parser; then what the package does with each when asked to elaborate and calibrate it (it knows none
of the operations, so this shows only that the form is readable text for it)."""
import sys

from lark.exceptions import LarkError

import bellman.syntax.parse as P

sys.path.insert(0, ".")
from test_bellman_reads import outcome

parser = P.build_parser()
CANDIDATES = {
    "named arguments and an empty call (needs the grammar to change)":
        "MeanOne(Truncated(LogNormal(), bot=-3, top=3), sd_log=0.1)",
    "operations as calls, the exponential written exp (the spelling taken)":
        "MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))",
    "operations as calls, the exponential written Exp":
        "MeanOne(Exp(Standardized(Truncated(Normal(0, 1), -3, 3), 0, 0.1)))",
    "the same, jumpless":
        "MeanOne(exp(Standardized(Jumpless(Truncated(Normal(0, 1), -3, inf)), 0, 0.1)))",
    "the same, a mixture with a truncated component":
        "MeanOne(Mixture((0.25, exp(Standardized(Truncated(Normal(0, 1), -3, 3), -0.3, 0.1))), (0.75, LogNormal(0.1, 0.2))))",
    "operations with arithmetic on a distribution":
        "MeanOne(Exp(0.1 * Standardized(Truncated(Normal(0, 1), -3, 3))))",
    "operations as calls, scaling apart from standardizing":
        "MeanOne(Exp(Scaled(Standardized(Truncated(Normal(0, 1), -3, 3)), 0.1)))",
    "a lognormal with a third argument, its standardized shape":
        "MeanOne(LogNormal(0, 0.1, Truncated(Normal(0, 1), -3, 3)))",
    "a wrapper named for what it sets":
        "MeanOne(SDLog(Exp(Truncated(Normal(0, 1), -3, 3)), 0.1))",
    "pairs standing in for names":
        "MeanOne(Truncated(LogNormal(0, 1), (bot, -3), (top, 3)), (sd_log, 0.1))",
    "the inputs written out, with stage parameters":
        "Truncated(LogNormal(μ_ψ, s_ψ), ψ_min, ψ_max)",
    "a mean-one lognormal":
        "MeanOne(LogNormal(0, 0.1))",
    "the exponential of a normal, with no operation around it":
        "exp(N(0, 1))",
}
for label, text in CANDIDATES.items():
    try:
        parser.parse(f"ψ ~ {text}\n")
        parsed = "parses"
    except LarkError as e:
        parsed = f"REFUSED by the parser ({type(e).__name__})"
    print(f"{label}:\n    {text}\n    -> {parsed}")
    if parsed == "parses" and not any(ch in text for ch in "ψσμ"):
        print(f"       elaboration and calibration in the package's example stage: {outcome(text)[:150]}")
