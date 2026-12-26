"""Drop-in upstream fix for `pinoycoach/pillarmind-yinde` -> `yinde/follower.py`.

Fixes:
  1. Ranks qualifying load elements (`tally[e] >= 3`) by actual highest visible
     tally instead of returning `dominant[0]` in `HONGFAN_ORDER` (where a 3-char
     element could beat a 4-char element).
  2. Leaves ties between equal-count load elements open (`None`) instead of
     breaking them arbitrarily by element order.
  3. Iterates only over existing pillars (`pos in pillars`), preventing `KeyError`
     if called on a 3-pillar chart without an hour pillar.
"""
from .tables import (
    HONGFAN_ORDER,
    MAIN_QI,
    PILLAR_ORDER,
    STEM_ELEMENT,
    is_load,
    is_support,
)


def follower_gate(pillars, hidden_stems, verdict, tally):
    """Return the uniquely dominant load element if the gate fires, else None."""
    if verdict != "weak" or "day" not in pillars:
        return None
    dm_element = STEM_ELEMENT[pillars["day"][0]]
    present = [name for name in PILLAR_ORDER if name in pillars]

    for name in present:
        if name != "day" and is_support(dm_element, STEM_ELEMENT[pillars[name][0]]):
            return None
    for name in present:
        if is_support(dm_element, STEM_ELEMENT[MAIN_QI[pillars[name][1]]]):
            return None
    for name in present:
        branch = pillars[name][1]
        for stem in hidden_stems.get(branch, []):
            if is_support(dm_element, STEM_ELEMENT[stem]):
                return None

    dominant = [e for e in HONGFAN_ORDER if is_load(dm_element, e) and tally.get(e, 0) >= 3]
    if not dominant:
        return None
    max_count = max(tally[e] for e in dominant)
    top = [e for e in dominant if tally[e] == max_count]
    if len(top) != 1:
        return None  # tied dominance: leave open rather than guess by HONGFAN_ORDER
    return top[0]
