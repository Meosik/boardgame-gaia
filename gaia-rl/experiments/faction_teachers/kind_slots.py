"""Comparison slots by action kind (pure, stdlib only).

User decisions E617/E618 2026-12-11: all comparison slots are chosen by action
kind; cost-paying power/QIC actions are kept apart from free ones; spaceship
actions are grouped together; artifact is separate; a composite move belongs
to every kind it does.
E619 2026-12-11: no separate spaceship kind (a ship is artifact + action spaces):
ship action spaces are cost-paying actions, spaceship entry is its own kind
'explore'; free-action conversions stay one kind.
"""

from __future__ import annotations

_SINGLE = {
    "Build": {"mine"},
    "PlaceLostPlanet": {"mine"},
    "ResearchAdvance": {"research"},
    "GaiaFormation": {"gaia"},
    "Pass": {"pass"},
    "FreeAction": {"conversion"},
    "ExamineArtifact": {"artifact"},
    "ExploreSpaceship": {"explore"},
    "SpecialAction": {"special"},
    "AmbasSwapPlanetaryInstitute": {"special"},
    "IvitsPlaceSpaceStation": {"special"},
    "MoweydsPlacePowerRing": {"special"},
    "TechTileSpecialAction": {"special"},
    "AcademyQicAction": {"special"},
    "FiraksDowngradeResearchLab": {"special", "research"},
    "BescodsLowestResearchAdvance": {"special", "research"},
    "SpaceGiantsGainTechTile": {"special", "research"},
    "RoundBoosterRangeBuild": {"special", "mine"},
    "RoundBoosterTerraformBuild": {"special", "mine"},
    "GleensBuildMine": {"special", "mine"},
    "SpaceGiantsBuildMine": {"special", "mine"},
    "RoundBoosterImmediateGaiaFormation": {"special", "gaia"},
    "RoundBoosterRangeGaiaFormation": {"special", "gaia"},
    "GleensGaiaFormation": {"special", "gaia"},
    "RoundBoosterRangeExploreSpaceship": {"special", "explore"},
    "GleensExploreSpaceship": {"special", "explore"},
    "SpaceshipCreditTerraform": {"costly", "mine"},
    "TwilightRangeBuild": {"costly", "mine"},
    "EclipseAsteroidMine": {"costly", "mine"},
    "RebellionFreeTradingStation": {"costly", "upgrade"},
    "TwilightRangeGaiaFormation": {"costly", "gaia"},
    "TFMarsGaiaFormation": {"costly", "gaia"},
    "RebellionGainTechTile": {"costly", "research"},
    "EclipseResearchBoost": {"costly", "research"},
    "TwilightRangeExploreSpaceship": {"costly", "explore"},
    "RebellionCreditsAndQic": {"costly"},
    "TFMarsTechBonus": {"costly"},
    "EclipsePlanetTypeBonus": {"costly"},
}

# type -> (base kinds, ((field, extra kind), ...)); extra added if field present and not None
_CONDITIONAL = {
    "Upgrade": ({"upgrade"}, (("tech_tile_choice", "research"),)),
    "PowerAction": ({"costly"}, (("coord", "mine"),)),
    "TinkeroidsUseTile": ({"special"}, (("coord", "mine"),)),
    "TwilightFreeResearchLab": ({"costly", "upgrade"}, (("tech_tile_choice", "research"),)),
}

_FED_TYPES = {
    "FormFederation": ({"federation"}, "bonus_build_coord"),
    "TwilightReplayFederationToken": ({"costly"}, "bonus_build_coord"),
}


def action_kinds(action: dict) -> frozenset:
    t = action.get("type")
    if t in _FED_TYPES:
        kinds = set(_FED_TYPES[t][0])
        if action.get("bonus_build_coord") is not None:
            kinds.add("mine")
        if action.get("bonus_tech_tile") is not None or action.get("bonus_research_track") is not None:
            kinds.add("research")
        return frozenset(kinds)
    if t in _CONDITIONAL:
        base, extras = _CONDITIONAL[t]
        kinds = set(base)
        for field, kind in extras:
            if action.get(field) is not None:
                kinds.add(kind)
        return frozenset(kinds)
    if t in _SINGLE:
        return frozenset(_SINGLE[t])
    return frozenset({"other:" + str(t)})


def fill_slots(items, limit: int = 8) -> list:
    if limit < 1:
        raise ValueError("limit must be >= 1")
    ordered = sorted(items, key=lambda it: -it[2])  # stable
    picked: list = []
    picked_idx: set = set()
    covered: set = set()
    for i, (key, kinds, _score) in enumerate(ordered):
        if len(picked) >= limit:
            break
        if kinds - covered:
            picked.append(key)
            picked_idx.add(i)
            covered |= kinds
    if len(picked) >= limit:
        return picked
    best: dict = {}
    for i, (_k, kinds, _s) in enumerate(ordered):
        for kind in kinds:
            best.setdefault(kind, i)  # first in sorted order = best score
    # kind order: best score desc, ties by first appearance (sorted index is that);
    # kinds sharing one best item tie-break by name so set order never decides.
    kind_order = sorted(best, key=lambda k: (best[k], k))
    while len(picked) < limit:
        progressed = False
        for kind in kind_order:
            if len(picked) >= limit:
                break
            for i, (key, kinds, _s) in enumerate(ordered):
                if i not in picked_idx and kind in kinds:
                    picked.append(key)
                    picked_idx.add(i)
                    progressed = True
                    break
        if not progressed:
            break
    return picked
