"""prefilter: drop banned, pruned and dominated candidates BEFORE the per-candidate scoring (owner 2026-12-15, E738).

Every teacher decision, every faction: the candidates the pruning tables (E362), fed_sat5, artifact_refill,
burn_floor and proto_tf would block, and federations that are dominated (same buildings, token and bonuses with more satellites),
are blocked inside the policy class's own rank, so (1) NativeFactionTeacher never forks them (it reuses its
commitments path: a candidate outside `required` is blocked without a fork), and (2) the unwrapped root ranking
(`Policies.rank.__wrapped__`, tools/parallel_search._prefetch) never shows them either. The baseline is frozen
(FROZEN.json), so the class attributes are patched from here. The later post-hoc wrappers (fed_sat5_scores ...) then
find these indices already blocked and do nothing.
Owner 2026-12-16 (E749): a Build on the seat's own formed Gaia planet is never dropped, whatever the reason."""
import json

DOMINANCE_REASON = 'prefilter: same federation with fewer satellites (owner 2026-12-15)'
REASON_PRUNE = 'prune: pruning tables (E362)'
REASON_FED_SAT = 'owner 2026-12-13/12-15: federation satellites at most 4 (first) / 5'
REASON_ARTIFACT = 'owner 2026-12-15: no artifact without 6 tokens left or refilled before the first federation'
REASON_BURN = 'owner 2026-12-14: burn only down to the adequate tokens (5, Nevlas 6, Taklons 4)'
REASON_PROTO_TF = 'owner 2026-12-16: no ProtoPlanet mine with Terraforming level 0'


def _tp():
    import teacher_patches
    return teacher_patches


def _ob():
    import owner_bans
    return owner_bans


def _dominated(candidates):
    groups = {}
    for i, c in enumerate(candidates):
        a = c['action']
        if a.get('type') != 'FormFederation':
            continue
        key = json.dumps([sorted(str(h) for h in a.get('hexes') or []), a.get('token'), a.get('bonus_build_coord'),
                          a.get('bonus_tech_tile'), a.get('bonus_research_track')], sort_keys=True, default=str)
        groups.setdefault(key, []).append(i)
    out = set()
    for idxs in groups.values():
        sizes = {i: len(candidates[i]['action'].get('satellite_hexes') or []) for i in idxs}
        least = min(sizes.values())
        out |= {i for i in idxs if sizes[i] > least}
    return out


def drops(snapshot):
    """{candidate index: reason} dropped before ranking; {} outside action phases or when it would drop everything."""
    ob = _ob()
    found = ob._acting(snapshot)
    candidates = snapshot.get('candidates') or []
    if not found or not candidates:
        return {}
    state, actor = found
    tp = _tp()
    guide = tp._guide
    result, parts = {}, {}

    def add(part, indices, reason):
        for i in sorted(indices):
            if i not in result:
                result[i] = reason
                parts[part] = True

    if guide.get('prune'):
        add('prune', tp.prune_indices(snapshot), REASON_PRUNE)
    for flag, ok, reason in (('fed_sat5', ob.fed_sat_ok, REASON_FED_SAT),
                             ('artifact_refill', ob.artifact_refill_ok, REASON_ARTIFACT),
                             ('burn_floor', ob.burn_floor_ok, REASON_BURN),
                             ('proto_tf', ob.proto_tf_ok, REASON_PROTO_TF)):
        if guide.get(flag):
            add(flag, {i for i, c in enumerate(candidates) if not ok(state, actor, c['action'])}, reason)
    add('prefilter', _dominated(candidates), DOMINANCE_REASON)
    # owner 2026-12-16, E749: the mine on the own formed Gaia planet is never dropped, whatever the reason
    formed = {str(c) for c in tp._formed_gaia_hexes(state, actor)}
    for i in [i for i in result if candidates[i]['action'].get('type') == 'Build'
              and str(candidates[i]['action'].get('coord')) in formed]:
        del result[i]
    if len(result) >= len(candidates):
        return {}
    for flag in parts:
        if flag != 'prune':
            tp.switch_hit(flag, snapshot)
    if result:
        tp.switch_hit('prefilter', snapshot)
    return result


def _post(self, scores, d):
    from current_actions.conservation import BLOCKED, PREFIX, blocked
    result = list(scores)
    for i, reason in d.items():
        result[i] = (BLOCKED, PREFIX + reason)
    if all(blocked(s) for s in result):
        return scores
    self.last_scores = result
    return result


def _copy(commitments):
    return {k: set(v) for k, v in commitments.items()}


def _native_rank(orig):
    def rank(self, snapshot):
        d = drops(snapshot)
        if not d:
            return orig(self, snapshot)
        from current_actions.conservation import identity
        key = identity(snapshot)
        candidates = snapshot['candidates']
        allowed = {identity(c['action']) for i, c in enumerate(candidates) if i not in d}
        genuine = self.commitments.get(key)
        if genuine:
            both = allowed & genuine
            if both:
                allowed = both
            else:
                self.commitments.pop(key, None)    # the remembered plan step is banned now: re-plan
                genuine = None
        saved = self.commitments
        self.commitments = _copy(saved) if genuine else {}
        self.commitments[key] = allowed
        try:
            scores = orig(self, snapshot)
        except ValueError:
            self.commitments = saved
            return _post(self, orig(self, snapshot), d)
        if genuine:
            self.commitments[key] = genuine
        else:
            self.commitments.pop(key, None)
        return _post(self, scores, d)
    rank._prefilter = True
    rank.__wrapped__ = orig
    return rank


def _block_rank(orig):
    def rank(self, snapshot):
        scores = orig(self, snapshot)
        d = drops(snapshot)
        return _post(self, scores, d) if d else scores
    rank._prefilter = True
    rank.__wrapped__ = orig
    return rank


def install():
    from current_actions.teacher import CurrentActionTeacher
    from current_actions.state_delta import StateDeltaTeacher
    from four_factions.teacher import NativeFactionTeacher
    for cls, wrap in ((NativeFactionTeacher, _native_rank), (CurrentActionTeacher, _block_rank),
                      (StateDeltaTeacher, _block_rank)):
        current = cls.__dict__.get('rank')
        if current is not None and getattr(current, '_prefilter', False):
            continue
        cls.rank = wrap(cls.rank)
