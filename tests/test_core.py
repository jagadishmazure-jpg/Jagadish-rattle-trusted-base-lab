import pytest
from trusted_base import Component, Registry, assess, rattle_shaped_example

def test_clean_proved_is_fully_proved():
    assert assess([Component("t", "proved")])["verdict"] == "FULLY PROVED"

def test_holes_cap_at_incomplete():
    r = assess([Component("t", "proved", holes=1)])
    assert r["verdict"] == "INCOMPLETE" and r["holes"] == 1

def test_more_proved_code_cannot_lift_hole_cap():
    comps = [Component(f"t{i}", "proved") for i in range(50)]
    comps.append(Component("open", "proved", holes=1))
    assert assess(comps)["verdict"] == "INCOMPLETE"

def test_trusted_component_makes_conditional():
    r = assess([Component("t", "proved"), Component("frontend", "trusted")])
    assert r["verdict"] == "CONDITIONAL" and r["trusted"] == ["frontend"]

def test_unverified_component_named_in_caps():
    r = assess([Component("t", "proved"), Component("link step", "unverified")])
    assert any("link step" in c for c in r["caps"])

def test_assumed_component_makes_conditional():
    r = assess([Component("t", "proved"), Component("machine model", "assumed")])
    assert r["verdict"] == "CONDITIONAL" and r["assumed"] == ["machine model"]

def test_axioms_collected_and_deduped():
    comps = [Component("a", "proved", axioms=("choice",)),
             Component("b", "proved", axioms=("choice", "excluded middle"))]
    assert assess(comps)["axioms"] == ["choice", "excluded middle"]

def test_axiom_alone_caps_verdict():
    r = assess([Component("t", "proved", axioms=("choice",))])
    assert r["verdict"] == "CONDITIONAL"

def test_registry_requires_owner_and_check():
    with pytest.raises(ValueError):
        Registry().add("no cpu bugs", "", "tests")

def test_registry_rejects_duplicates():
    reg = Registry().add("x", "ops", "audit")
    with pytest.raises(ValueError):
        reg.add("x", "ops", "audit")

def test_untested_assumptions_reported():
    reg = Registry().add("a", "ops", "audit", tested=True).add("b", "ops", "audit")
    assert [a.statement for a in reg.untested()] == ["b"]

def test_assumptions_cap_verdict():
    reg = Registry().add("no kernel bugs", "ops", "pinned kernel", tested=True)
    r = assess([Component("t", "proved")], reg)
    assert r["verdict"] == "CONDITIONAL"
    assert any("assumption" in c for c in r["caps"])

def test_invalid_kind_rejected():
    with pytest.raises(ValueError):
        Component("t", "probably-fine")

def test_negative_holes_rejected():
    with pytest.raises(ValueError):
        Component("t", "proved", holes=-1)

def test_empty_inventory_rejected():
    with pytest.raises(ValueError):
        assess([])

def test_rattle_shaped_example_is_incomplete():
    comps, reg = rattle_shaped_example()
    r = assess(comps, reg)
    assert r["verdict"] == "INCOMPLETE" and r["holes"] == 2

def test_rattle_shaped_holes_closed_is_conditional():
    comps, reg = rattle_shaped_example()
    r = assess([c for c in comps if c.holes == 0], reg)
    assert r["verdict"] == "CONDITIONAL"

def test_rattle_shaped_axioms_declared():
    comps, reg = rattle_shaped_example()
    assert assess(comps, reg)["axioms"] == ["choice", "excluded middle"]

def test_claim_never_says_fully_proved_when_capped():
    comps, reg = rattle_shaped_example()
    assert "NOT yet proved" in assess(comps, reg)["claim"]

def test_conditional_claim_lists_caps():
    r = assess([Component("t", "proved"), Component("frontend", "trusted")])
    assert "proved IF" in r["claim"] and "frontend" in r["claim"]
