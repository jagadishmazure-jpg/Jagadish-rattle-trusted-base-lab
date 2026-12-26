"""Trusted-base accounting, simulated offline.

By Aventure Cloud. This is a teaching simulation, not Rattle and not AnTT.
It models one idea: a verification claim is only as strong as everything
you still have to trust. Proved components add strength; trusted and
unverified components, open holes, declared axioms, and environment
assumptions each cap the verdict. The cap is mechanical: no amount of
proved code upgrades a claim past an open hole.
"""
from dataclasses import dataclass, field

KINDS = ("proved", "trusted", "unverified", "assumed")


@dataclass
class Component:
    name: str
    kind: str                 # proved | trusted | unverified | assumed
    holes: int = 0            # open proof holes inside it
    axioms: tuple = ()        # declared axioms it depends on
    note: str = ""

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}, got {self.kind!r}")
        if self.holes < 0:
            raise ValueError("holes cannot be negative")
        if not self.name.strip():
            raise ValueError("component needs a name")


@dataclass
class Assumption:
    statement: str            # e.g. "no CPU errata affect emitted code"
    owner: str                # who watches it
    check_method: str         # how it is tested or monitored
    tested: bool = False      # model-match tested, not proved


class Registry:
    """Assumptions registry: every assumption needs an owner and a check."""

    def __init__(self):
        self.assumptions = []

    def add(self, statement, owner, check_method, tested=False):
        if not statement.strip() or not owner.strip() or not check_method.strip():
            raise ValueError("assumption needs statement, owner and check_method")
        if any(a.statement == statement for a in self.assumptions):
            raise ValueError(f"duplicate assumption: {statement!r}")
        self.assumptions.append(Assumption(statement, owner, check_method, tested))
        return self

    def untested(self):
        return [a for a in self.assumptions if not a.tested]


def assess(components, registry=None):
    """Return the strongest honest verdict the trusted base allows."""
    if not components:
        raise ValueError("no components: nothing to assess")
    proved = [c for c in components if c.kind == "proved"]
    trusted = [c for c in components if c.kind == "trusted"]
    unverified = [c for c in components if c.kind == "unverified"]
    assumed = [c for c in components if c.kind == "assumed"]
    holes = sum(c.holes for c in components)
    axioms = sorted({ax for c in components for ax in c.axioms})
    assumptions = list(registry.assumptions) if registry else []
    caps = []
    if holes:
        caps.append(f"{holes} open hole(s): proof incomplete")
    if unverified:
        caps.append("unverified in the trusted base: "
                    + ", ".join(c.name for c in unverified))
    if trusted:
        caps.append("trusted, not proved: " + ", ".join(c.name for c in trusted))
    if assumed:
        caps.append("assumed, not proved: " + ", ".join(c.name for c in assumed))
    if axioms:
        caps.append("depends on declared axioms: " + ", ".join(axioms))
    if assumptions:
        untested = [a for a in assumptions if not a.tested]
        caps.append(f"{len(assumptions)} environment assumption(s)"
                    + (f", {len(untested)} untested" if untested else ", all tested"))
    if holes:
        verdict = "INCOMPLETE"
    elif caps:
        verdict = "CONDITIONAL"
    else:
        verdict = "FULLY PROVED"
    return {
        "verdict": verdict,
        "proved": [c.name for c in proved],
        "trusted": [c.name for c in trusted],
        "unverified": [c.name for c in unverified],
        "assumed": [c.name for c in assumed],
        "holes": holes,
        "axioms": axioms,
        "assumptions": [a.statement for a in assumptions],
        "caps": caps,
        "claim": _claim(verdict, proved, caps),
    }


def _claim(verdict, proved, caps):
    names = ", ".join(c.name for c in proved) or "nothing"
    if verdict == "FULLY PROVED":
        return f"{names}: proved, with an empty trusted base beyond the checker."
    if verdict == "INCOMPLETE":
        return (f"{names}: NOT yet proved. Open holes cap the claim; "
                "finish the proof before claiming anything.")
    return (f"{names}: proved IF the trusted base holds. Caps: "
            + "; ".join(caps) + ".")


def rattle_shaped_example():
    """A fictional inventory shaped like the reported Rattle trusted base.

    Names are generic teaching labels, not a claim about any real build.
    """
    components = [
        Component("backend MIR-to-x86 theorem", "proved",
                  axioms=("excluded middle", "choice")),
        Component("surface frontend source-to-MIR", "trusted"),
        Component("AnTT checker kernel", "trusted"),
        Component("final binary link (AnTT + musl)", "unverified"),
        Component("x86/Linux machine model", "assumed",
                  note="model match tested, not proved"),
        Component("application proof with open goals", "proved", holes=2),
    ]
    reg = Registry()
    reg.add("no kernel bugs affect the executable", "platform team",
            "run on pinned kernel, watch advisories", tested=True)
    reg.add("no CPU errata affect emitted instructions", "platform team",
            "differential tests on target hardware", tested=True)
    reg.add("no debugger attaches and mutates memory", "operations",
            "ptrace policy and audit log", tested=False)
    reg.add("no writes through /proc alter the process", "operations",
            "mount and permission review", tested=False)
    return components, reg
