"""Badges: special feats, worked out from the saved progress. Nothing extra is stored."""

from engine.scoring import TWO_STAR_MARK

CLEAN_LEVELS = 10
BOSSES = 5
STARS = 30


def no_hint_worlds(state):
    """Return the worlds cleared completely without buying a hint."""
    worlds = []
    for world in sorted({level.world for level in state.levels}):
        levels = [level for level in state.levels if level.world == world]
        if all(level.id in state.cleared and not state.progress_for(level).hints_used()
               for level in levels):
            worlds.append(world)
    return worlds


def badge_list(state):
    """Return every badge as (name, what it takes, True if earned)."""
    cleared = [level for level in state.levels if level.id in state.cleared]
    progress = [state.progress_for(level) for level in cleared]
    clean = sum(1 for item in progress if item.passed_quality == 1.0)
    bosses = sum(1 for level in cleared if level.boss)
    stars = sum(item.stars for item in progress)
    sharp = sum(1 for item in progress if item.best_score >= TWO_STAR_MARK)
    return [
        ("First Light", "clear a level", bool(cleared)),
        ("Clean Coder", f"full code quality in {CLEAN_LEVELS} levels", clean >= CLEAN_LEVELS),
        ("No Hints", "clear a whole world without a hint", bool(no_hint_worlds(state))),
        ("Boss Hunter", f"beat {BOSSES} bosses", bosses >= BOSSES),
        ("Star Collector", f"earn {STARS} stars", stars >= STARS),
        ("Sharpshooter", "two stars or better in 20 levels", sharp >= 20),
        ("Factory Saver", "beat the last boss", "boss-10" in state.cleared),
    ]


def do_badges(state, arguments):
    """badges - show which badges are earned."""
    if arguments:
        return "badges does not take anything after it. Type just: badges"
    badges = badge_list(state)
    earned = sum(1 for _, _, done in badges if done)
    lines = [f"BADGES · {earned} of {len(badges)}", ""]
    for name, how, done in badges:
        mark = "[x]" if done else "[ ]"
        lines.append(f"  {mark} {name:<15} {how}")
    return "\n".join(lines)
