import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from trusted_base import Component, Registry, assess, rattle_shaped_example

components, reg = rattle_shaped_example()
print(json.dumps(assess(components, reg), indent=2))
print()
clean = [Component("toy adder theorem", "proved")]
print("clean toy:", assess(clean)["verdict"], "-", assess(clean)["claim"])
print()
conditional = [c for c in components if c.holes == 0]
print("holes closed:", assess(conditional, reg)["verdict"])
for cap in assess(conditional, reg)["caps"]:
    print("  cap:", cap)
