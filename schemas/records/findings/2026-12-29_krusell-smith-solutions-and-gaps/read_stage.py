"""Does Bellman's package read household.bl as a stage, and take the model's numbers?

    uv run --no-project --python 3.12 \
        --with "bellman @ git+https://github.com/econ-ark/bellman@a05e7bdaee8caf301dad2abddff1856bcdd0c457#subdirectory=packages/bellman" \
        python -I read_stage.py household.bl

The numbers are those of the 2010 comparison without its benefit, which are the 1998 economy's in other units of labor. The
rule's coefficients are of the usual size and solve nothing. Nothing is solved here."""
import sys

from bellman.stage import Stage, load_stage

# from a state (row) to a state (column): bad times and unemployed, bad and employed, good and unemployed, good and employed
CHAIN = ((0.525, 0.35, 0.03125, 0.09375), (0.038889, 0.836111, 0.002083, 0.122917),
         (0.09375, 0.03125, 0.291667, 0.583333), (0.009115, 0.115885, 0.024306, 0.850694))
NUMBERS = {"β": 0.99, "α": 0.36, "δ": 0.025, "Π": CHAIN, "Z": (0.99, 0.99, 1.01, 1.01), "L": (1.0, 1.0, 0.96 / 0.9, 0.96 / 0.9),
           "e": (0.0, 1 / 0.9, 0.0, 1 / 0.9), "A_0": (0.085, 0.085, 0.095, 0.095), "A_1": (0.965, 0.965, 0.962, 0.962)}

record = load_stage(sys.argv[1])
Stage(record)
print("read as a stage: yes")
stage = Stage({**record, "calibration": NUMBERS})
print("takes the numbers:", {name: getattr(stage.par[name], "value", None) for name in ("β", "α", "δ")})
