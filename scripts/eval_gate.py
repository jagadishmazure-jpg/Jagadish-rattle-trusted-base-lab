import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from trusted_base import Component, Registry, assess, rattle_shaped_example

components, reg = rattle_shaped_example()
full = assess(components, reg)
closed = assess([c for c in components if c.holes == 0], reg)
clean = assess([Component("toy theorem", "proved")])
checks = [
    full["verdict"] == "INCOMPLETE" and full["holes"] == 2,
    closed["verdict"] == "CONDITIONAL",
    clean["verdict"] == "FULLY PROVED",
    "excluded middle" in full["axioms"] and "choice" in full["axioms"],
    len(reg.untested()) == 2,
]
print("checks:", checks)
ok = all(checks)
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
