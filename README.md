# Rattle Trusted Base Lab

By Aventure Cloud

Fictional, offline lab simulating trusted-base accounting: proved
components add strength, while trusted and unverified components, open
proof holes, declared axioms, and environment assumptions each cap the
verdict a verification claim may honestly make. Holes cap hardest — the
verdict stays INCOMPLETE no matter how much proved code surrounds them.
An assumptions registry forces every assumption to carry an owner and a
check method, and separates tested assumptions from untested ones.
Standard library only.

This is a teaching simulation, not Rattle and not AnTT. The example
inventory is shaped like the reported Rattle trusted base (proved
backend theorem, trusted frontend, unverified final link, assumed
machine model, declared axioms) with generic teaching labels.

## How to run
    python scripts/demo.py
    python scripts/eval_gate.py
    python -m pytest -q

## Honest limits
Verdict caps here are a teaching model, not a formal logic. Real
trusted-base analysis also weighs checker size, proof-term checking,
hardware errata, and operational controls. A CONDITIONAL verdict is not
a failure — it is the honest form of most real verification claims.
