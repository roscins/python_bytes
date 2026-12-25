"""The ending of the game and its credits, shown after the last boss."""

FINAL_BOSS = "boss-10"

ENDING = """THE FACTORY IS AWAKE.

The last lamp turns green. Belts run, arms swing, routes cross without
a single collision. Snek slithers to the window and watches the night
shift begin, with nobody left to repair.

Snek: "SYSTEMS ONLINE. ALL OF THEM."
Snek: "YOU WROTE EVERY LINE, TECHNICIAN."
"""

CREDITS = """CREDITS

Python Bytes
Made by        roscins
Built with     Claude Code
Language       Python, standard library only
Curriculum     follows the topics of OsloMet's Python courses;
               the game is not an official course or grade

Thank you for playing."""


def game_is_finished(state):
    """Return True if the last boss has been beaten."""
    return FINAL_BOSS in state.cleared


def ending_text():
    """Return the ending and the credits."""
    return ENDING + "\n" + CREDITS


def do_credits(state, arguments):
    """credits - show the ending again, once the last boss is beaten."""
    if arguments:
        return "credits does not take anything after it. Type just: credits"
    if not game_is_finished(state):
        return "The credits roll when the last boss is beaten."
    return ending_text()
