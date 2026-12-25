"""Fuzz-test the game with simulated players (see docs/design/fuzzing.md).

Usage:
    python tools/fuzz.py                     1000 games
    python tools/fuzz.py --games 100         a quick run
    python tools/fuzz.py --seed 4711         replay one game and show what happened
    python tools/fuzz.py --first-seed 5000   other games than last time

It writes fuzz-report.md, and the steps of each failure to fuzz-out/.
Both are ignored by Git. Linux only: it needs Landlock to protect your files.
The exit code is 0 if every game passed.
"""

import argparse
import json
import multiprocessing
import os
import sys
import time
from pathlib import Path

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
if str(PROJECT_FOLDER) not in sys.path:
    sys.path.insert(0, str(PROJECT_FOLDER))

from tools.fuzzing.drivers import run_plan  # noqa: E402
from tools.fuzzing.landlock import abi_version  # noqa: E402
from tools.fuzzing.players import plan  # noqa: E402
from tools.fuzzing.shrink import shrink  # noqa: E402

REPORT = PROJECT_FOLDER / "fuzz-report.md"
OUTPUT_FOLDER = PROJECT_FOLDER / "fuzz-out"
MAX_REPORT_LINES = 60


def play_seed(seed):
    """Play the game of one seed."""
    return run_plan(plan(seed))


def describe_step(step):
    """Return one step as short text."""
    if step["op"] == "line":
        return repr(step["text"])[:40]
    if step["op"] == "keys":
        return "keys " + repr(step["data"])[:40]
    if step["op"] == "solve":
        return f"{step['kind']} answer {step['level']} w{step['wave']}"
    if step["op"] == "resize":
        return f"resize {step['columns']}x{step['rows']}"
    return f"kill {step['signal']}"


def group_failures(results):
    """Return {(invariant, detail): [results]}, most frequent first."""
    groups = {}
    for result in results:
        for problem in result["problems"]:
            groups.setdefault(tuple(problem), []).append(result)
    return dict(sorted(groups.items(), key=lambda item: -len(item[1])))


def shrink_group(job):
    """Shrink the smallest failing seed of one group; return its report entry."""
    signature, results, budget = job
    seed = min(result["seed"] for result in results)
    whole = plan(seed)

    def still_fails(steps):
        """Play the shorter game and look for the same failure."""
        found = run_plan(dict(whole, steps=steps))["problems"]
        return signature in [tuple(problem) for problem in found]

    steps, flaky = whole["steps"], True
    for _ in range(2):
        if still_fails(steps):
            flaky = False
            break
    if not flaky:
        steps = shrink(steps, still_fails, budget)
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    name = OUTPUT_FOLDER / f"{seed}-{signature[0]}.json"
    name.write_text(json.dumps(dict(whole, steps=steps, signature=signature), indent=1), encoding="utf-8")
    return signature, len(results), seed, whole, steps, flaky, name.name


def report_text(results, entries, seconds):
    """Return the report, at most MAX_REPORT_LINES lines."""
    failed = [result for result in results if result["problems"]]
    hangs = [r for r in failed if any(p[0] == "HANG" for p in r["problems"])]
    lines = ["# Fuzz report",
             f"runs {len(results)} · passes {len(results) - len(failed)} · failures {len(failed)} · "
             f"hangs {len(hangs)} · time {seconds:.0f} s", ""]
    notes = sorted({note for result in results for note in result["notes"]})
    lines.extend(f"Design item: {note}" for note in notes)
    for number, (signature, count, seed, whole, steps, flaky, name) in enumerate(entries):
        shown = "; ".join(describe_step(step) for step in steps[:8])
        if len(steps) > 8:
            shown += f"; … {len(steps) - 8} more"
        block = [f"## {signature[0]}: {signature[1]}",
                 f"{count} runs · seed {seed} ({whole['player']}, {whole['mode']})"
                 + (" · flaky" if flaky else "") + f" · fuzz-out/{name}",
                 f"steps ({len(steps)}): {shown}"]
        if len(lines) + len(block) >= MAX_REPORT_LINES:
            lines.append(f"… {len(entries) - number} more groups")
            break
        lines.extend(block)
    return "\n".join(lines) + "\n"


def replay(seed, file):
    """Play one game again and show everything about it."""
    game = json.loads(Path(file).read_text(encoding="utf-8")) if file else plan(seed)
    print(f"seed {game['seed']}: {game['player']}, {game['mode']}, {len(game['steps'])} steps")
    result = run_plan(game, keep_output=True)
    for problem in result["problems"]:
        print("FAIL", *problem)
    if result["problems"]:
        shown = result.get("screen" if game["mode"] == "key" else "output", "")
        print(shown[-2000:])
        print(result.get("errors", ""))
    else:
        print("PASS")
    return 1 if result["problems"] else 0


def main(argv=None):
    """Read the command line and fuzz."""
    parser = argparse.ArgumentParser(description="Fuzz-test Python Bytes.")
    parser.add_argument("--games", type=int, default=1000)
    parser.add_argument("--first-seed", type=int, default=1)
    parser.add_argument("--seed", type=int, help="replay one game")
    parser.add_argument("--replay", help="replay a shrunk file from fuzz-out/")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    parser.add_argument("--shrink-seconds", type=float, default=60.0)
    options = parser.parse_args(argv)
    if abi_version() < 1:
        print("The fuzzer needs Linux with Landlock, so that it cannot damage your files.")
        return 2
    if options.seed is not None or options.replay:
        return replay(options.seed, options.replay)
    started = time.monotonic()
    seeds = range(options.first_seed, options.first_seed + options.games)
    with multiprocessing.Pool(options.jobs) as pool:
        results = []
        for result in pool.imap_unordered(play_seed, seeds):
            results.append(result)
            if len(results) % 100 == 0:
                bad = sum(1 for r in results if r["problems"])
                print(f"{len(results)} games, {bad} failed", flush=True)
        jobs = [(signature, group, options.shrink_seconds)
                for signature, group in group_failures(results).items()]
        entries = pool.map(shrink_group, jobs[:20], chunksize=1)
    text = report_text(results, entries, time.monotonic() - started)
    REPORT.write_text(text, encoding="utf-8")
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    (OUTPUT_FOLDER / "results.json").write_text(json.dumps(results), encoding="utf-8")
    print(text.split("\n")[1])
    return 1 if any(result["problems"] for result in results) else 0


if __name__ == "__main__":
    sys.exit(main())
