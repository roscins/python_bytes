"""What play and submit do in a boss level.

Starting a boss level begins a BossFight (engine/boss.py). Each submit
grades the player's file against the boss's hidden tests, drains the health
bar, and uses up a try if any test still fails. Winning clears the boss
level through the same apply_submission as normal levels, so XP, coins and
unlocking work the same.
"""

from engine.ending import FINAL_BOSS, ending_text
from engine.boss import RESTART, WON, BossFight
from engine.friendly import friendly_message
from engine.progression_help import next_level_to_play
from engine.results_screen import reward_lines
from engine.rewards import apply_submission
from engine.submission import grade_text
from render.boss_screen import boss_screen, boss_text, hp_drain_frames, load_boss_art

# Messages that explain a crash or unreadable code. They say nothing about
# the hidden tests, so they can be shown in a boss fight.
SAFE_MESSAGE_STARTS = [
    "Your program stopped with an error",
    "Your program ran for more than",
    "Python cannot read your code",
    "Your code has no function named",
]


def current_screen(fight, plain=False):
    """Return the boss screen for the fight as it is now (words only if `plain`)."""
    level = fight.level
    if plain:
        return boss_text(level.id, level.title, fight.hp_left, fight.hp_total, fight.lives,
                         fight.shown_time())
    art = load_boss_art(level.sprite)
    return boss_screen(level.id, level.title, fight.hp_left, fight.hp_total, fight.lives,
                       fight.shown_time(), art)


def start_boss_fight(state, level):
    """Begin a new fight against `level` and return its boss screen."""
    state.boss_fight = BossFight(level, untimed=state.accessible)
    return current_screen(state.boss_fight, state.plain)


def drain_or_text(fight, hp_from, hp_to, lives_left, plain):
    """Return the health bar draining as frames, or one frame of words in the plain mode."""
    level = fight.level
    if plain:
        return [boss_text(level.id, level.title, hp_to, fight.hp_total, lives_left, fight.shown_time())]
    return hp_drain_frames(level.id, level.title, hp_from, hp_to, fight.hp_total, lives_left,
                           fight.shown_time(), load_boss_art(level.sprite))


def safe_problem(result):
    """Return the first message that explains a crash or unreadable code, or ""."""
    for check in result.checks:
        if check.passed:
            continue
        for start in SAFE_MESSAGE_STARTS:
            if check.message.startswith(start):
                return check.message
    return ""


def win_frames(state, level, fight, submissions, hp_before, lives_before):
    """Record the win and return the frames: the health draining, then the reward."""
    reward = apply_submission(state, level, submissions)
    state.boss_fight = None
    # The fight is over: the next typed line is a command, not boss code.
    state.coding = False
    frames = drain_or_text(fight, hp_before, 0, lives_before, state.plain)
    lines = ["BOSS DEFEATED."]
    lines.extend(reward_lines(level, reward))
    following = next_level_to_play(state)
    if following is not None and not state.keys:
        lines.append(f"Next: play {following.id}")
    frames[-1] = frames[-1] + "\n\n" + "\n".join(lines)
    # The full screen shows the ending as pages of its own.
    if level.id == FINAL_BOSS and not state.keys:
        frames[-1] = frames[-1] + "\n\n" + ending_text()
    return frames


def submit_to_boss(state, level):
    """Grade the player's boss file and update the fight; return text or frames to show."""
    fight = state.boss_fight
    if fight is None or fight.level.id != level.id:
        # For example after quitting and starting the game again.
        fight = BossFight(level, untimed=state.accessible)
        state.boss_fight = fight

    if fight.time_is_up():
        fight.restart()
        return (current_screen(fight, state.plain)
                + "\n\nTIME'S UP. The fight starts again: 3 tries, full health and a new timer.")

    submission = grade_text(level.waves[0], 1, state.wave_code(level, 1))
    submissions = [submission]
    if submission.result is None:
        return "Type your code first, then :submit."

    hp_before = fight.hp_left
    lives_before = fight.lives
    outcome = fight.submit_result(submission.result)

    if outcome == WON:
        return win_frames(state, level, fight, submissions, hp_before, lives_before)

    # Otherwise the outcome is HIT (a life lost) or RESTART (the last life lost).
    if outcome == RESTART:
        message = "The boss knocked you out. The fight starts again: 3 tries, full health."
        frames = [current_screen(fight, state.plain)]
    else:
        frames = drain_or_text(fight, hp_before, fight.hp_left, fight.lives, state.plain)
        message = (f"HIT! {fight.hp_left} hidden tests still failing. "
                   f"One try is used up: {fight.lives} left.")
    problem = safe_problem(submission.result)
    if problem:
        message = message + "\n" + friendly_message(problem)
    frames[-1] = frames[-1] + "\n\n" + message
    return frames
