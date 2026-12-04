"""How Bellman's public parser renders the texts of the samples file: the parse tree of a declaration's right side."""
import json, sys
import bellman.syntax.parse as P
parser = P.build_parser()
for text in ("MeanOne(exp(Standardized(Truncated(Normal(0, 1), -3, inf), 0, 0.1)))",
             "Mixture((0.25, PointMass(0.3)), (0.75, LogNormal(-0.5, 0.2)))",
             "FiniteDiscrete((0.5, 1.5), (0.5, 0.5))"):
    tree = parser.parse(f"y ~ {text}\n")
    print(text); print(tree.pretty()[:1500]); print('---')
