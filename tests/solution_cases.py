"""Cases for tests/test_solution_cases.py.

Each case is (level id, wave number from 0, description, change). The change
is a whole text, or (old, new) pairs applied to the wave's right solution,
or {file: change} for a project.
"""

VALID = []
WRONG = []


def valid(level, wave, description, change):
    """Add a solution that must pass."""
    VALID.append((level, wave, description, change))


def wrong(level, wave, description, change):
    """Add a solution that must fail."""
    WRONG.append((level, wave, description, change))


# World 1
valid("1-1", 1, "single quotes and another comment", [
    ("# Snek's start-up message", "# boot"), ('print("SYSTEM CHECK")', "print('SYSTEM CHECK')")])
wrong("1-1", 1, "no comment", [("# Snek's start-up message\n", "")])
wrong("1-1", 1, "a misspelt line", [("VOICE MODULE OK", "VOICE MODUL OK")])
valid("1-1", 2, "extra spaces at line ends", "ONE  \nTHREE\n\n")
wrong("1-1", 2, "prints the comment line too", "ONE\nTWO\nTHREE")
wrong("1-1", 2, "types the quotes", '"ONE"\n"THREE"')

valid("1-2", 1, "assigns True straight after False, prints type with a variable", [
    ("print(type(battery_level))", "kind = type(battery_level)\nprint(kind)")])
wrong("1-2", 1, "keeps is_online False", [("is_online = True\n", "")])
wrong("1-2", 1, "types the type name by hand", [
    ("print(type(battery_level))", 'print("<class \'float\'>")')])
valid("1-2", 2, "trailing new line", "9\n5\n<class 'str'>\n")
wrong("1-2", 2, "backup follows power", "9\n9\n<class 'str'>")
wrong("1-2", 2, "9 taken as int", "9\n5\n<class 'int'>")

valid("1-3", 1, "splits the hours with int()", [
    ("total_minutes = int(capacity / power_draw * 60)\n", "hours = capacity / power_draw\n"),
    ('total_minutes // 60)', 'int(hours))'),
    ('total_minutes % 60)', 'int((hours - int(hours)) * 60))')])
wrong("1-3", 1, "prints the hours as a float", [
    ("total_minutes = int(capacity / power_draw * 60)", "total_minutes = capacity / power_draw * 60")])
wrong("1-3", 1, "types the numbers", [
    ('total_minutes // 60)', '6)'), ('total_minutes % 60)', '15)')])
valid("1-3", 2, "float() for both readings", [("int(first)", "float(first)")])
wrong("1-3", 2, "divides only the second reading", [
    ("(int(first) + float(second)) / 2", "int(first) + float(second) / 2")])
wrong("1-3", 2, "types the answer", [("round(average, 1))", "72.8)")])

valid("1-4", 1, "math.isclose for both tolerances", [
    ("gap = abs(reading_a - reading_b)\n", "import math\n"),
    ("gap <= 0.5", "math.isclose(reading_a, reading_b, rel_tol=0, abs_tol=0.5)"),
    ("gap <= 0.01 * abs(reading_b)",
     "math.isclose(reading_a, reading_b, rel_tol=0, abs_tol=0.01 * abs(reading_b))")])
valid("1-4", 1, "divides the gap by reading_b", [
    ("gap <= 0.01 * abs(reading_b)", "gap / abs(reading_b) <= 0.01")])
wrong("1-4", 1, "Exact is always False", [("reading_a == reading_b)", "False)")])
wrong("1-4", 1, "< for 1 %", [("gap <= 0.01", "gap < 0.01")])
wrong("1-4", 1, "gap without abs()", [("abs(reading_a - reading_b)", "reading_a - reading_b")])
wrong("1-4", 1, "isclose relative to the larger reading", [
    ("gap = abs(reading_a - reading_b)\n", "import math\ngap = abs(reading_a - reading_b)\n"),
    ("gap <= 0.01 * abs(reading_b)", "math.isclose(reading_a, reading_b, rel_tol=0.01)")])
valid("1-4", 2, "trailing spaces", "False \nTrue\nTrue\nTrue")
wrong("1-4", 2, "exact comparison taken as True", "True\nFalse\nTrue\nTrue")
wrong("1-4", 2, "rounding forgotten", "False\nTrue\nTrue\nFalse")

valid("1-5", 1, "unpacks the split line", [
    ('timestamp = parts[0]\ncode = parts[1].upper()\nvalue = float(parts[2])',
     'timestamp, code, number = parts\ncode = code.upper()\nvalue = float(number)')])
wrong("1-5", 1, "forgets upper()", [("parts[1].upper()", "parts[1]")])
wrong("1-5", 1, "forgets strip()", [("line.strip().split", "line.split")])
wrong("1-5", 1, "value left as text", [("float(parts[2])", "parts[2]"), (":>8.2f", ":>8")])
valid("1-5", 2, "strips inside the replace line", [
    ('cleaned = message.replace("#", " ")\ncleaned = cleaned.strip()',
     'cleaned = message.replace("#", " ").strip()')])
wrong("1-5", 2, "removes every # instead", [('replace("#", " ")', 'replace("#", "")')])

valid("boss-1", 0, "replaces the field names", [
    ('unit = parts[0][5:].upper()', 'unit = parts[0].split(":")[1].upper()'),
    ('volts = float(parts[1][6:])', 'volts = float(parts[1].split(":")[1])'),
    ('math.isclose(total, 11.1)', 'abs(total - 11.1) < 0.000001')])
valid("boss-1", 0, "compares the rounded total", [
    ("math.isclose(total, 11.1)", "round(total, 1) == 11.1")])
wrong("boss-1", 0, "compares floats with ==", [("math.isclose(total, 11.1)", "total == 11.1")])
wrong("boss-1", 0, "unit in lower case", [("parts[0][5:].upper()", "parts[0][5:]")])
wrong("boss-1", 0, "MATCH always True", [("math.isclose(total, 11.1)", "True")])

# World 2
valid("2-1", 1, "keeps millivolts, converts in the offset", [
    ("sensor = float(input()) / 1000", "sensor_mv = float(input())"),
    ("offset = reference - sensor", "offset = reference - sensor_mv / 1000")])
wrong("2-1", 1, "no conversion to volts", [("float(input()) / 1000", "float(input())")])
wrong("2-1", 1, "sensor minus reference", [("reference - sensor", "sensor - reference")])
wrong("2-1", 1, "a prompt in input()", [("float(input()) / 1000", 'float(input("mV: ")) / 1000')])
valid("2-1", 2, "converts in the sum", [
    ("first = int(input())", "first = input()"), ("second = int(input())", "second = input()"),
    ("first + second", "int(first) + int(second)")])
wrong("2-1", 2, "float prints 42.0", [
    ("first = int(input())", "first = float(input())"),
    ("second = int(input())", "second = float(input())")])

valid("2-2", 1, "nested ifs for the hysteresis", [
    ('if temperature >= 90 or (previous == "CRITICAL" and temperature >= 85):',
     'was_critical = previous == "CRITICAL"\n'
     'if temperature >= 90 or was_critical and temperature >= 85:'),
    ('previous != "OK"', 'not previous == "OK"')])
wrong("2-2", 1, "no hysteresis", [
    (' or (previous == "CRITICAL" and temperature >= 85)', ""),
    (' or (previous != "OK" and temperature >= 65)', "")])
wrong("2-2", 1, "if instead of elif", [("elif temperature", "if temperature")])
valid("2-2", 2, "same answer", "False True\nB\n")
wrong("2-2", 2, "the text 0 taken as false", "False False\nC")
wrong("2-2", 2, "takes the last branch", "False True\nC")

valid("2-3", 1, "while True with a break at 100", [
    ("while battery < 100:\n    command = input()\n",
     "while True:\n    if battery >= 100:\n        break\n    command = input()\n")])
wrong("2-3", 1, "status also charges", [("        continue\n", "")])
wrong("2-3", 1, "one step too many", [("battery < 100", "battery <= 100")])
valid("2-3", 2, "adds in an else branch", [
    ("        break\n    total += packet", "        break\n    else:\n        total += packet")])
wrong("2-3", 2, "takes 1 off again but counts wrong", [
    ("    if packet == -1:\n        break\n    total += packet",
     "    total += packet\n    if packet == -1:\n        break")])

valid("2-4", 1, "a running cell index", [
    ("total = 0\n", "total = 0\nindex = 0\n"),
    ('if grid[row * 5 + column] == "#":\n            print(f"{row},{column}")\n            total += 1',
     'if grid[index] == "#":\n            print(f"{row},{column}")\n            total += 1\n'
     '        index += 1')])
wrong("2-4", 1, "column first", [("grid[row * 5 + column]", "grid[column * 5 + row]")])
wrong("2-4", 1, "counts from 1", [('f"{row},{column}"', 'f"{row + 1},{column + 1}"')])
valid("2-4", 2, "loops over the whole grid", [
    ("for row in range(5):\n    for column in range(5):\n"
     '        if grid[row * 5 + column] == "#":\n            total += 1',
     'for cell in grid:\n    if cell == "#":\n        total += 1')])
wrong("2-4", 2, "counts only the last row", [
    ("total = 0\nfor row in range(5):\n", "for row in range(5):\n    total = 0\n")])

valid("2-5", 1, "middle written as low plus half", [
    ("guess = (low + high) / 2\ntries = 0", "guess = low + (high - low) / 2\ntries = 0")])
wrong("2-5", 1, "moves the wrong end", [
    ("        low = guess\n    else:\n        high = guess",
     "        high = guess\n    else:\n        low = guess"),
    ("while abs(guess ** 2 - target) >= tolerance:\n    if guess",
     "while abs(guess ** 2 - target) >= tolerance and tries < 50:\n    if guess")])
wrong("2-5", 1, "no plan", [("# Plan: set low and high around the root\n"
                             "# Then: halve the range until close enough\n", "")])
valid("2-5", 2, "same answer", "1 8\n2 12\n3 10\n")
wrong("2-5", 2, "range includes 4", "1 8\n2 12\n3 10\n4 11")
wrong("2-5", 2, "halves the other way", "1 8\n2 4\n3 6")

valid("boss-2", 0, "bisection with while True", [
    ("while low <= high:", "while True:")])
valid("boss-2", 0, "counts the pings before printing", [
    ('    print("PING", middle)\n    pings += 1', '    pings = pings + 1\n    print(f"PING {middle}")')])
wrong("boss-2", 0, "linear search", [
    ("middle = (low + high) // 2", "middle = low"), ("low = middle + 1", "low += 1")])
wrong("boss-2", 0, "warm starts above 40", [("heat >= 40", "heat > 40")])
wrong("boss-2", 0, "charges once", [("while battery < 60:", "if battery < 60:")])

# World 3
valid("3-1", 1, "extends the shelf", [
    ('for part in delivery.split(","):\n    shelf.append(part)',
     'shelf.extend(delivery.split(","))')])
valid("3-1", 1, "sorted() instead of sort()", [("shelf.sort()", "shelf = sorted(shelf)")])
wrong("3-1", 1, "removes every broken part", [("if broken in shelf:", "while broken in shelf:")])
wrong("3-1", 1, "does not sort", [("shelf.sort()\n", "")])
wrong("3-1", 1, "appends the delivery as one name", [
    ('for part in delivery.split(","):\n    shelf.append(part)', "shelf.append(delivery)")])

valid("3-2", 1, "names the differences", [
    ("    return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5",
     "    across = x2 - x1\n    up = y2 - y1\n    return (across ** 2 + up ** 2) ** 0.5")])
wrong("3-2", 1, "never moves the arm", [("    x = point[0]\n    y = point[1]\n", "")])
wrong("3-2", 1, "prints instead of returning", [
    ("    return ((x2", "    print((x2")])

valid("3-3", 1, "returns a bracketed tuple", [
    ("        tries += 1\n    return guess, tries\n\n# Compare",
     "        tries = tries + 1\n    return (guess, tries)\n\n# Compare")])
wrong("3-3", 1, "bisection used for newton", [
    ("root, tries = newton_root(target, tolerance=0.0001)",
     "root, tries = bisect_root(target, tolerance=0.0001)")])
wrong("3-3", 1, "default tolerance for newton", [
    ("newton_root(target, tolerance=0.0001)", "newton_root(target)")])

valid("3-4", 1, "copies the two lists by hand", [
    ("    variant = copy.deepcopy(robot)\n", "    variant = [new_name, robot[1], robot[2][:]]\n")])
wrong("3-4", 1, "shallow copy", [("copy.deepcopy(robot)", "robot[:]")])
wrong("3-4", 1, "no clone", [("copy.deepcopy(robot)", "robot")])
valid("3-4", 2, "list() and a copy of each inner list", [
    ("tuned = settings[:]", "tuned = list(settings)"),
    ("copy.deepcopy(rack)", "[rack[0][:], rack[1][:]]")])
wrong("3-4", 2, "shallow spare rack", [("copy.deepcopy(rack)", "rack.copy()")])
wrong("3-4", 2, "default list still shared", [
    ("def log_event(event, log=None):", "def log_event(event, log=[]):")])
valid("3-4", 3, "with comments, another order", "16: c  # deep copy\n1: a\n9: b\n")
wrong("3-4", 3, "two categories swapped", "1: b\n9: a\n16: c")
wrong("3-4", 3, "marks one line only", "1: a")

valid("3-5", 1, "counts with enumerate and unpacks on its own line", [
    ("for number, (time, reading) in enumerate(history, 1):\n",
     "for number, record in enumerate(history, start=1):\n    time, reading = record\n")])
wrong("3-5", 1, "equal counts as above", [("reading > limit", "reading >= limit")])
wrong("3-5", 1, "a list instead of a set", [
    ("alerts = set()", "alerts = []"), ("alerts.add(time)", "alerts.append(time)")])
valid("3-5", 2, "symmetric difference from either and both", [
    ("only_one = old ^ new", "only_one = either - both")])
wrong("3-5", 2, "counts from 0", [("enumerate(names, 1)", "enumerate(names)")])
wrong("3-5", 2, "one-sided difference", [("old ^ new", "old - new")])

valid("boss-3", 0, "max() over the positions, slicing to copy", [
    ("new_items = items.copy()", "new_items = items[:]"),
    ("    best = 0\n    for index, amount in enumerate(amounts):\n"
     "        if amount > amounts[best]:\n            best = index\n",
     "    best = amounts.index(max(amounts))\n")])
valid("boss-3", 0, "low items by index", [
    ("    for name, amount in zip(names, amounts):\n        if amount < limit:\n"
     "            low.append(name)",
     "    for index in range(len(names)):\n        if amounts[index] < limit:\n"
     "            low.append(names[index])")])
wrong("boss-3", 0, "changes the book", [("new_items = items.copy()", "new_items = items")])
wrong("boss-3", 0, "last one wins a tie", [("amount > amounts[best]", "amount >= amounts[best]")])
wrong("boss-3", 0, "at the limit counts as low", [("amount < limit", "amount <= limit")])

# World 4
valid("4-1", 1, "if/else counting and from-import of the timer", [
    ("import time\n", "from time import perf_counter\n"),
    ("    catalogue[name] = catalogue.get(name, 0) + count",
     "    if name in catalogue:\n        catalogue[name] += count\n"
     "    else:\n        catalogue[name] = count"),
    ("    start = time.perf_counter()", "    start = perf_counter()"),
    ("time.perf_counter() - start", "perf_counter() - start")])
wrong("4-1", 1, "does not time anything", [
    ("    start = time.perf_counter()\n", ""), ("time.perf_counter() - start", "0.0")])
wrong("4-1", 1, "later delivery replaces the total", [
    ("catalogue.get(name, 0) + count", "count")])
valid("4-1", 2, "with comments", "1: a\n2: b\n3: c  # no repeats\n4: d\n")
wrong("4-1", 2, "list and tuple swapped", "1: b\n2: a\n3: c\n4: d")
wrong("4-1", 2, "one left open", "1: a\n2: b\n3: c")

valid("4-2", 1, "while True and break", [
    ('line = input()\nwhile line != "done":\n    try:',
     'while True:\n    line = input()\n    if line == "done":\n        break\n    try:'),
    ('        print(f"OK {level}")\n    line = input()', '        print(f"OK {level}")'),
    ("level < 0 or level > 100", "not 0 <= level <= 100")])
wrong("4-2", 1, "0 refused", [("level < 0", "level <= 0")])
wrong("4-2", 1, "own message for int()", [('print(f"ERROR {error}")', 'print("ERROR out of range")')])
valid("4-2", 2, "appends inside try, not-empty assert by truth", [
    ('        value = float(text)\n    except ValueError:\n        print(f"SKIP {text}")\n'
     '    else:\n        good.append(value)',
     '        good.append(float(text))\n    except ValueError:\n        print(f"SKIP {text}")'),
    ("assert len(values) > 0", "assert values")])
wrong("4-2", 2, "assert still allows empty", [("len(values) > 0", "len(values) >= 0")])
wrong("4-2", 2, "appends in finally", [("    else:\n        good.append", "    finally:\n        good.append")])

valid("4-3", 1, "exists check first, DictReader not needed", [
    ('if len(row) == 2 and row[1].isdigit() and int(row[1]) <= 100:',
     'if len(row) == 2 and row[1].isdigit() and 0 <= int(row[1]) < 101:'),
    ('    with open(source, encoding="utf-8", newline="") as log:',
     '    with source.open(encoding="utf-8", newline="") as log:')])
valid("4-3", 1, "import pathlib", [
    ("from pathlib import Path\n", "import pathlib\n"),
    ("source = Path(log_name)", "source = pathlib.Path(log_name)")])
wrong("4-3", 1, "header counted as line 0", [("start=2", "start=1")])
wrong("4-3", 1, "no upper limit", [(" and int(row[1]) <= 100", "")])
wrong("4-3", 1, "100 refused", [("<= 100", "< 100")])
valid("4-3", 2, "writes both lines at once", [
    ('    report.write(f"rows: {count}\\n")\n    report.write(f"total: {total}\\n")',
     '    report.write(f"rows: {count}\\ntotal: {total}\\n")')])
wrong("4-3", 2, "total not added up", [("total += int", "total = int")])
wrong("4-3", 2, "no new lines", [('{count}\\n', '{count}'), ('{total}\\n', '{total}')])

valid("4-4", 1, "index loop and chained comparison", [
    ("    for reading in readings:\n        if reading >= low and reading <= high:",
     "    for index in range(len(readings)):\n        if low <= readings[index] <= high:")])
wrong("4-4", 1, "tests never called", [("# Run the tests after every change.\ntest_count_safe()", "")])
wrong("4-4", 1, "tests miss the upper limit", [
    ("    assert count_safe([9, 10, 20, 21], 10, 20) == 2\n", "")])
wrong("4-4", 1, "upper bug left", [("reading <= high", "reading < high")])
valid("4-4", 2, "another order", "11: c\n6: a\n9: b\n")
wrong("4-4", 2, "fraction fault missed", "6: a\n9: b")
wrong("4-4", 2, "categories swapped", "6: b\n9: a\n11: c")

valid("4-5", 1, "while-free palindrome with and", [
    ("    if text[0] != text[-1]:\n        return False\n    return is_palindrome(text[1:-1])",
     "    return text[0] == text[-1] and is_palindrome(text[1:-1])"),
    ("    if n in memo:\n        return memo[n]\n    memo[n]",
     "    if n not in memo:\n        memo[n]"),
])
wrong("4-5", 1, "slicing palindrome", [
    ("    if len(text) <= 1:\n        return True\n    if text[0] != text[-1]:\n"
     "        return False\n    return is_palindrome(text[1:-1])", "    return text == text[::-1]")])
wrong("4-5", 1, "memo never stored", [
    ("    memo[n] = fib_memo(n - 1, memo, calls) + fib_memo(n - 2, memo, calls)\n    return memo[n]",
     "    return fib_memo(n - 1, memo, calls) + fib_memo(n - 2, memo, calls)")])
valid("4-5", 2, "max stored in the other branch", [
    ("    if levels[0] > best:\n        return levels[0]\n    return best",
     "    if levels[0] > best:\n        best = levels[0]\n    return best"),
    ("    result = relays(n - 1, memo, calls) + relays(n - 2, memo, calls)\n    memo[n] = result\n"
     "    return result",
     "    memo[n] = relays(n - 1, memo, calls) + relays(n - 2, memo, calls)\n    return memo[n]")])
wrong("4-5", 2, "memo still not stored", [("    memo[n] = result\n", "")])
wrong("4-5", 2, "mirror repeats the last letter", [("+ text[0]\n", "+ text[-1]\n")])

valid("boss-4", 0, "DictReader-free loop, += count", [
    ("            counts[name] = counts.get(name, 0) + 1",
     "            if name not in counts:\n                counts[name] = 0\n"
     "            counts[name] += 1"),
    ("counts = {}", "counts = dict()")])
valid("boss-4", 0, "a helper reads the file", [
    ('test_is_warning()\nwith open("sensors.csv", newline="") as source:\n'
     '    reader = csv.reader(source)\n    next(reader)\n    report = build_report(reader)',
     'with open("sensors.csv", newline="") as source:\n'
     '    rows = list(csv.reader(source))[1:]\nreport = build_report(rows)')])
wrong("boss-4", 0, "total() by sum()", [
    ("    if len(numbers) == 0:\n        return 0\n    return numbers[0] + total(numbers[1:])",
     "    return sum(numbers)")])
wrong("boss-4", 0, "limit counts as a warning", [("value > limit", "value >= limit")])
wrong("boss-4", 0, "test misses the limit", [("    assert not is_warning(10, 10)\n", "")])

# World 5
valid("5-1", 1, "total by a loop, whole modules in the report", {
    "lab/maths.py": [("    return sum(numbers)",
                      "    result = 0\n    for number in numbers:\n        result += number\n"
                      "    return result")]})
wrong("5-1", 1, "no main guard", {
    "main.py": [('if __name__ == "__main__":\n    main()', "main()")]})
wrong("5-1", 1, "limit counts as a warning", {
    "lab/checks.py": [("value > limit", "value >= limit")]})
wrong("5-1", 1, "header not skipped", {"main.py": [("        next(reader)\n", "")]})
valid("5-1", 2, "same answer", "3\nTrue\n__main__\n3\n")
wrong("5-1", 2, "name of the file", "3\nTrue\nmain\n")
wrong("5-1", 2, "pi taken from math", "3.141592653589793\nTrue\n__main__\n3")

valid("5-2", 1, "counts through the instance's class", [
    ("Robot.count += 1", "type(self).count += 1"),
    ("if self.battery >= steps:\n            self.position += steps\n"
     "            self.battery -= steps",
     "if self.battery < steps:\n            return\n        self.position += steps\n"
     "        self.battery -= steps")])
wrong("5-2", 1, "count per instance", [("Robot.count += 1", "self.count += 1")])
wrong("5-2", 1, "needs more than enough battery", [("self.battery >= steps", "self.battery > steps")])
valid("5-2", 2, "same answer", "5 1\n2 2\n")
wrong("5-2", 2, "charge shared", "5 5\n2 2")
wrong("5-2", 2, "made per robot", "5 1\n1 1")

valid("5-3", 1, "chained comparison in the setters", [
    ("value < 0 or value > 100", "not 0 <= value <= 100"),
    ("value < 0 or value > 10:", "not 0 <= value <= 10:")])
wrong("5-3", 1, "__init__ skips the setters", [
    ("        self.battery = battery\n        self.speed = speed",
     "        self._battery = battery\n        self._speed = speed")])
wrong("5-3", 1, "no lower limit for speed", [("value < 0 or value > 10:", "value > 10:")])
valid("5-3", 2, "min/max free: repeats the check in __init__ through the setter", [
    ("        self.speed = speed\n", "        self._speed = 0\n        self.speed = speed\n")])
wrong("5-3", 2, "clamps only in __init__ above 10", [
    ("        self.speed = speed\n", "        self._speed = min(speed, 10)\n")])
wrong("5-3", 2, "types 0", [("print(motor.speed)", "print(0)")])

valid("5-4", 1, "tuple equality and sum-friendly radd", [
    ("return self.x == other.x and self.y == other.y",
     "return (self.x, self.y) == (other.x, other.y)"),
    ("        if other == 0:\n            return self\n        return self + other",
     "        return Vector2D(self.x + other, self.y + other)")])
wrong("5-4", 1, "is_close without abs()", [
    ("abs(self.x - other.x) < 0.001 and abs(self.y - other.y) < 0.001",
     "self.x - other.x < 0.001 and self.y - other.y < 0.001")])
wrong("5-4", 1, "__eq__ uses is_close", [
    ("return self.x == other.x and self.y == other.y", "return self.is_close(other)")])
wrong("5-4", 1, "orders by x only", [
    ("(self.x, self.y) < (other.x, other.y)", "self.x < other.x")])
valid("5-4", 2, "orders with if", [
    ("        return (self.x, self.y) < (other.x, other.y)",
     "        if self.x == other.x:\n            return self.y < other.y\n"
     "        return self.x < other.x")])
wrong("5-4", 2, "hash still by id", [("hash((self.x, self.y))", "hash(id(self))")])
wrong("5-4", 2, "radd still adds 0", [
    ("        if other == 0:\n            return self\n", "")])

valid("5-5", 1, "keeps a length counter", [
    ("        self.head = None\n\n    def add", "        self.head = None\n        self.size = 0\n\n"
     "    def add"),
    ('        """Walk to the end and link a new node."""\n',
     '        """Walk to the end and link a new node."""\n        self.size += 1\n'),
    ("return len(list(iter(self)))", "return self.size")])
wrong("5-5", 1, "queue on a list", [
    ("self.items = deque()", "self.items = []"), ("self.items.popleft()", "self.items.pop(0)")])
wrong("5-5", 1, "linked list on a list", [
    ("        self.head = None\n\n    def add", "        self.head = None\n        self.all = []\n\n"
     "    def add")])
wrong("5-5", 1, "newest served first", [("self.items.popleft()", "self.items.pop()")])
valid("5-5", 2, "appends left and pops right", [
    ("self.items.append(item)", "self.items.appendleft(item)"),
    ("self.items.popleft()", "self.items.pop()")])
wrong("5-5", 2, "still a list", [
    ("self.items = deque()", "self.items = []"), ("self.items.popleft()", "self.items.pop(0)")])
wrong("5-5", 2, "len still one short", [
    ("return len(self.items)", "return len(self.items) - 1")])

valid("boss-5", 0, "tuple equality and a for loop in serve", {
    "robot/parts.py": [
        ("return self.x == other.x and self.y == other.y",
         "return (self.x, self.y) == (other.x, other.y)"),
        ("value < 0 or value > 100", "not 0 <= value <= 100")]})
wrong("boss-5", 0, "take() serves the newest", {
    "robot/parts.py": [("return self.items.popleft()", "return self.items.pop()")]})
wrong("boss-5", 0, "costs more than it has", {
    "robot/core.py": [("self.battery.charge >= 10", "self.battery.charge > 10")]})
wrong("boss-5", 0, "no main guard", {
    "main.py": [('if __name__ == "__main__":\n    main()', "main()")]})

# World 6
valid("6-1", 1, "joins with f-strings on the report of super()", {
    "robots.py": [('return super().report() + " [tracked]"',
                   'return f"{super().report()} [tracked]"'),
                  ("    count = 0\n    for robot in robots:\n"
                   "        if isinstance(robot, WeldingRobot):\n            count += 1\n"
                   "    return count",
                   "    return sum(isinstance(robot, WeldingRobot) for robot in robots)")]})
wrong("6-1", 1, "bases in the wrong order", {
    "robots.py": [("TrackedCourier(Tracked, DeliveryRobot)", "TrackedCourier(DeliveryRobot, Tracked)")]})
wrong("6-1", 1, "type() instead of isinstance()", {
    "robots.py": [("isinstance(robot, WeldingRobot)", "type(robot) == WeldingRobot")]})
valid("6-1", 2, "names Robot.__init__ through super with arguments", [
    ("super().__init__(battery)", "super(Welder, self).__init__(battery)")])
wrong("6-1", 2, "order of the bases unchanged", [
    ("class LoggedWelder(Logger, Welder):", "class LoggedWelder(Welder, Logger):")])
wrong("6-1", 2, "sets battery by hand to a number", [
    ("super().__init__(battery)", "self.battery = 70")])

valid("6-2", 1, "list comprehension in read_all", {
    "sensors.py": [("    reports = []\n    for device in devices:\n"
                    "        reports.append(device.report())\n    return reports",
                    "    return [device.report() for device in devices]")]})
wrong("6-2", 1, "Sensor is not abstract", {"sensors.py": [("    @abstractmethod\n", "")]})
wrong("6-2", 1, "BeaconTag inherits from Sensor", {
    "sensors.py": [("class BeaconTag:", "class BeaconTag(Sensor):")]})
wrong("6-2", 1, "no hint on read_all", {
    "sensors.py": [("(devices: list[Reportable]) -> list[str]:", "(devices):")]})
valid("6-2", 2, "read() calls angle()", [
    ("    def read(self) -> int:\n        return tilt_raw",
     "    def angle(self) -> int:\n        return tilt_raw\n\n"
     "    def read(self) -> int:\n        return self.angle()")])
wrong("6-2", 2, "controller asks for the type", [
    ("    def read(self) -> int:\n        return tilt_raw",
     "    def angle(self) -> int:\n        return tilt_raw"),
    ("    print(device.read())",
     "    if isinstance(device, Tilt):\n        print(device.angle())\n"
     "    else:\n        print(device.read())")])
wrong("6-2", 2, "types the reading", [("return tilt_raw", "return 45")])
valid("6-2", 3, "another order", "16: c\n8: a\n15: b")
wrong("6-2", 3, "type check and coupling swapped", "8: a\n15: c\n16: b")
wrong("6-2", 3, "misses the missing method", "15: b\n16: c")

valid("6-3", 1, "__exit__ returns None, raise from", [
    ('        print("Belt stopped")\n        return False', '        print("Belt stopped")'),
    ("    except KeyError:\n        raise UnknownPartFault(part)",
     "    except KeyError as error:\n        raise UnknownPartFault(part) from error")])
wrong("6-3", 1, "looks before it leaps", [
    ("    try:\n        return speeds[part]\n    except KeyError:\n        raise UnknownPartFault(part)",
     "    if part not in speeds:\n        raise UnknownPartFault(part)\n    return speeds[part]")])
wrong("6-3", 1, "belt guard swallows the fault", [
    ('        print("Belt stopped")\n        return False', '        print("Belt stopped")\n        return True')])
valid("6-3", 2, "logger.warning with arguments", [
    ('logging.warning(f"motor at {fault}")', 'logging.warning("motor at %s", fault)')])
wrong("6-3", 2, "still swallows", [("return False", "return True")])
wrong("6-3", 2, "catches Exception instead of the family", [
    ("class MotorFault(ConveyorFault):", "class MotorFault(Exception):"),
    ("except ConveyorFault as fault:", "except Exception as fault:")])
valid("6-3", 3, "another order", "13: c\n12: b\n3: a")
wrong("6-3", 3, "bare except and pass swapped", "3: a\n12: c\n13: b")
wrong("6-3", 3, "misses LBYL", "12: b\n13: c")

valid("6-4", 1, "nested table and shared state objects", [
    ('TABLE = {\n', 'FLAT = {\n'),
    ('def run_table(events):', 'TABLE = {}\nfor (mode, event), after in FLAT.items():\n'
     '    TABLE.setdefault(mode, {})[event] = after\n\ndef run_table(events):'),
    ("TABLE.get((state, event), state)", "TABLE[state].get(event, state)")])
wrong("6-4", 1, "run_states reuses the table", [
    ("    mode = Idle()\n    names = []\n    for event in events:\n"
     "        mode = mode.handle(event)\n        names.append(mode.name)\n    return names",
     "    names = []\n    for state in run_table(events):\n        names.append(state.name)\n"
     "    return names")])
wrong("6-4", 1, "run_table ignores TABLE", [
    ("        state = TABLE.get((state, event), state)",
     "        cls = {Mode.IDLE: Idle, Mode.RUNNING: Running, Mode.PAUSED: Paused,\n"
     "               Mode.FAULT: Fault}[state]\n        state = Mode[cls().handle(event).name]")])
wrong("6-4", 1, "unknown event goes to idle", [
    ("TABLE.get((state, event), state)", "TABLE.get((state, event), Mode.IDLE)")])
valid("6-4", 2, "checks the key first", [
    ("    mode = TABLE.get((mode, event), mode)",
     "    if (mode, event) in TABLE:\n        mode = TABLE[(mode, event)]")])
wrong("6-4", 2, "resume still goes idle", [
    ('(Mode.PAUSED, "resume"): Mode.RUNNING', '(Mode.PAUSED, "resume"): Mode.IDLE')])
wrong("6-4", 2, "string case left", [("case Mode.PAUSED:", 'case "PAUSED":')])
valid("6-4", 3, "another order", "14: c\n10: c\n8: b\n2: a")
wrong("6-4", 3, "table row and branch swapped", "2: b\n8: a\n10: c\n14: c")
wrong("6-4", 3, "only the two new-event lines", "2: a\n8: b")

valid("6-5", 1, "min() for the best option", [
    ("    best = options[0]\n    for kd in options:\n"
     "        error = total_error(simulate(kp, ki, kd, target, steps, dt), target)\n"
     "        if error < total_error(simulate(kp, ki, best, target, steps, dt), target):\n"
     "            best = kd\n    return best",
     "    return min(options, key=lambda kd: total_error(\n"
     "        simulate(kp, ki, kd, target, steps, dt), target))")])
wrong("6-5", 1, "position moves without dt", [("position += speed * dt", "position += speed")])
wrong("6-5", 1, "last error never stored", [("        self.last_error = error\n        return",
                                             "        return")])
wrong("6-5", 1, "error without abs()", [("total += abs(target - position)",
                                         "total += target - position")])
valid("6-5", 2, "writes the sums out", [
    ("self.integral += error * dt", "self.integral = self.integral + error * dt"),
    ("speed += (command - speed) / 2.0 * dt", "speed += dt * (command - speed) / 2")])
wrong("6-5", 2, "integral still replaced", [
    ("self.integral += error * dt", "self.integral = error * dt")])
wrong("6-5", 2, "last error still not kept", [("self.last_error = error", "self.error = error")])
valid("6-5", 3, "another order", "24: d\n20: c\n14: b\n11: a")
wrong("6-5", 3, "fallback and sign swapped", "11: a\n14: b\n20: d\n24: c")
wrong("6-5", 3, "misses the swallowed exit", "14: b\n20: c\n24: d")

valid("boss-6", 0, "isinstance decides the return value", {
    "plant/faults.py": [("        if isinstance(error, LineFault):\n"
                         "            self.log.append(str(error))\n            return True\n"
                         "        return False",
                         "        line_fault = isinstance(error, LineFault)\n"
                         "        if line_fault:\n            self.log.append(str(error))\n"
                         "        return line_fault")]})
wrong("boss-6", 0, "SafeStop swallows everything", {
    "plant/faults.py": [("            return True\n        return False",
                         "        return True")]})
wrong("boss-6", 0, "done counts failed parts", {
    "plant/robots.py": [("        if weight > 50:", "        self.done += 1\n        if weight > 50:"),
                        ('        self.done += 1\n        return f"{self.name} welds',
                         '        return f"{self.name} welds')]})
wrong("boss-6", 0, "unknown event goes idle", {
    "plant/modes.py": [("TRANSITIONS.get((mode, event), mode)",
                        "TRANSITIONS.get((mode, event), Mode.IDLE)")]})

# World 7
valid("7-1", 1, "from the module, counts with a comprehension", [
    ("slots = [bank] * robots", "slots = [bank for _ in range(robots)]")])
valid("7-1", 1, "from-import of deepcopy and getrefcount", [
    ("import copy\nimport sys\n", "from copy import deepcopy\nfrom sys import getrefcount\n"),
    ("copy.deepcopy", "deepcopy"), ("sys.getrefcount", "getrefcount")])
wrong("7-1", 1, "shallow backup", [("copy.deepcopy(bank)", "copy.copy(bank)")])
wrong("7-1", 1, "types the growth", [("print(sys.getrefcount(bank) - before)", "print(2)")])
valid("7-1", 2, "same answer", "3 2 2\n[1, 7]\n[1]\n1\nTrue\n")
wrong("7-1", 2, "copy taken as deep", "3 2 2\n[1]\n[1]\n1\nTrue")
wrong("7-1", 2, "b taken as a copy", "2 2 2\n[1, 7]\n[1]\n1\nTrue")

valid("7-2", 1, "builds the text on two lines", [
    ('    return f"{name} {args} loud={loud} {kwargs}"',
     '    text = f"{name} {args}"\n    return f"{text} loud={loud} {kwargs}"')])
wrong("7-2", 1, "name not positional-only", [("name, /, *args", "name, *args")])
wrong("7-2", 1, "options not unpacked", [("**options))", "options))")])
valid("7-2", 2, "same answer", "['7H', 'KD']\nAnn-3\n{'player': 'Bo'}\nCy:2\n{'bet': 5}\n")
wrong("7-2", 2, "middle keeps every card", "['AS', '7H', 'KD', '2C']\nAnn-3\n{'player': 'Bo'}\nCy:2\n{'bet': 5}")
wrong("7-2", 2, "sep stays in notes", "['7H', 'KD']\nAnn-3\n{'player': 'Bo'}\nCy-2\n{'sep': ':', 'bet': 5}")

valid("7-3", 1, "from-import of reduce, list comprehension filter", [
    ("import functools\n", "from functools import reduce\n"),
    ("functools.reduce", "reduce")])
valid("7-3", 1, "str.strip in map", [("map(lambda text: text.strip(), texts)", "map(str.strip, texts)")])
wrong("7-3", 1, "total with sum()", [
    ("return functools.reduce(lambda result, value: result + value, readings, 0)",
     "return sum(readings)")])
wrong("7-3", 1, "over or equal", [("reading > self.limit", "reading >= self.limit")])
wrong("7-3", 1, "empty total crashes", [("result + value, readings, 0)", "result + value, readings)")])
valid("7-3", 2, "same answer", "16\n[]\nTrue\n[]\nTrue False\n")
wrong("7-3", 2, "map read twice", "16\n[6, 16, 10]\nTrue\n[]\nTrue False")
wrong("7-3", 2, "zip read twice", "16\n[]\nTrue\n[('a', 3), ('b', 8), ('c', 5)]\nTrue False")

valid("7-4", 1, "list comprehension for the readers", [
    ("readers = []\nfor port in ports:\n    readers.append(make_reader(port))",
     "readers = [make_reader(port) for port in ports]")])
wrong("7-4", 1, "count shared by all readers", [
    ('def make_reader(port):\n    """Build a reader for one port."""\n    count = 0\n',
     'count = 0\n\ndef make_reader(port):\n    """Build a reader for one port."""\n'),
    ("        nonlocal count", "        global count")])
wrong("7-4", 1, "one pass only", [("range(2)", "range(1)")])
valid("7-4", 2, "same answer", "enclosing\nunbound\nglobal\n3 3\n1 3\n")
wrong("7-4", 2, "no late binding", "enclosing\nunbound\nglobal\n1 3\n1 3")
wrong("7-4", 2, "global read in inner", "global\nunbound\nglobal\n3 3\n1 3")

valid("7-5", 1, "lru_cache with brackets, from functools import cache not needed", [
    ("@lru_cache\n", "@lru_cache(maxsize=None)\n")])
wrong("7-5", 1, "no wraps in count_calls", [
    ('    """Count the calls of func."""\n    @wraps(func)\n', '    """Count the calls of func."""\n')])
wrong("7-5", 1, "no cache", [("@lru_cache\n", ""), ("print(steps.cache_info().currsize)", "print(31)")])
wrong("7-5", 1, "arguments not passed on", [
    ('            print(f"{label}: {func.__name__}")\n            return func(*args, **kwargs)',
     '            print(f"{label}: {func.__name__}")\n            return func(*args)')])
valid("7-5", 2, "same answer", "A in\nB in\nbeep\nB out\nA out\nwrapper\n")
wrong("7-5", 2, "B runs first", "B in\nA in\nbeep\nA out\nB out\nwrapper")
wrong("7-5", 2, "name kept", "A in\nB in\nbeep\nB out\nA out\nbeep")
valid("7-5", 3, "another order", "19: d\n18: c\n12: b\n6: a")
wrong("7-5", 3, "wraps and retry swapped", "6: a\n12: b\n18: d\n19: c")
wrong("7-5", 3, "misses the closure count", "6: a\n18: c\n19: d")

valid("boss-7", 0, "from-import free decorators, a join in status", {
    "panel/decorators.py": [("            for attempt in range(1, times + 1):\n"
                             "                try:\n"
                             "                    return func(*args, **kwargs)\n"
                             "                except ValueError:\n"
                             "                    if attempt == times:\n"
                             "                        raise",
                             "            for _ in range(times - 1):\n"
                             "                try:\n"
                             "                    return func(*args, **kwargs)\n"
                             "                except ValueError:\n"
                             "                    pass\n"
                             "            return func(*args, **kwargs)")],
    "panel/core.py": [("from functools import lru_cache, reduce\n",
                       "import functools\nfrom functools import lru_cache\n"),
                      ("return reduce(", "return functools.reduce(")]})
wrong("boss-7", 0, "late-binding scalers", {
    "panel/instruments.py": [("return [make_scaler(factor) for factor in factors]",
                              "return [lambda value: value * factor for factor in factors]")]})
wrong("boss-7", 0, "no cache for the routes", {"panel/core.py": [("@lru_cache\n", "")]})
wrong("boss-7", 0, "ok_summary with join", {
    "panel/core.py": [('    return reduce(lambda text, entry: f"{text}, {entry}" if text else entry,\n'
                       '                  good, "")', '    return ", ".join(good)')]})

# World 8
valid("8-1", 1, "compares with a plain if", [
    ('    level = "HIGH" if reading.value > 20 else "OK"',
     '    level = "OK"\n    if reading.value > 20:\n        level = "HIGH"'),
    ("    sensor, room, value = reading\n    print(Alert(sensor, room, value, level))",
     "    print(Alert(*reading, level))")])
wrong("8-1", 1, "no default value", [(", defaults=[0.0]", ""), ('Reading("SPARE", "roof")', 'Reading("SPARE", "roof", 0.0)'),
                                     ('["sensor", "room", "value"]', '["sensor", "room", "val"]')])
wrong("8-1", 1, "20 counts as high", [("reading.value > 20", "reading.value >= 20")])
wrong("8-1", 1, "station never counts", [("    station.count += 1\n", "")])
valid("8-1", 2, "same answer", "True\nTrue\nFalse\nFalse\n")
wrong("8-1", 2, "plain objects taken as equal", "True\nTrue\nFalse\nTrue")
wrong("8-1", 2, "dataclass equals a tuple", "True\nTrue\nTrue\nFalse")

valid("8-2", 1, "extend with += on a generator, list(key) slices", {
    "main.py": "\"\"\"A rack of parts.\"\"\"\n\n\nclass PartsRack:\n"
               "    \"\"\"Behaves like a list.\"\"\"\n\n"
               "    def __init__(self, parts):\n        \"\"\"Copy the parts.\"\"\"\n"
               "        self.parts = []\n        self.parts += parts\n\n"
               "    def __len__(self):\n        \"\"\"Count.\"\"\"\n        return len(self.parts)\n\n"
               "    def __getitem__(self, key):\n        \"\"\"One part, or a new rack.\"\"\"\n"
               "        if type(key) is slice:\n            return PartsRack(self.parts[key])\n"
               "        return self.parts[key]\n\n"
               "    def receive(self, names):\n        \"\"\"Add the names.\"\"\"\n"
               "        self.parts += names\n"})
wrong("8-2", 1, "keeps the list it was given", {
    "main.py": "class PartsRack:\n    def __init__(self, parts):\n        self.parts = parts\n"
               "    def __len__(self):\n        return len(self.parts)\n"
               "    def __getitem__(self, key):\n        if isinstance(key, slice):\n"
               "            return PartsRack(self.parts[key])\n        return self.parts[key]\n"
               "    def receive(self, names):\n        self.parts += names\n"})
wrong("8-2", 1, "slice gives a list", {
    "main.py": "class PartsRack:\n    def __init__(self, parts):\n        self.parts = list(parts)\n"
               "    def __len__(self):\n        return len(self.parts)\n"
               "    def __getitem__(self, key):\n        return self.parts[key]\n"
               "    def receive(self, names):\n        self.parts += names\n"})
valid("8-2", 2, "same answer", "pin\n1 2\n['cog', 'led', 'rod']\n('bolt',)\n")
wrong("8-2", 2, "spare keeps the old list", "rod\n1 2\n['cog', 'led', 'rod']\n('bolt',)")
wrong("8-2", 2, "tuple changed in place", "pin\n2 2\n['cog', 'led', 'rod']\n('bolt',)")

valid("8-3", 1, "a while loop collects the slice", {
    "main.py": "from itertools import count, islice\n\n\nclass SampleIterator:\n"
               "    def __init__(self, values):\n        self.left = iter(list(values))\n"
               "    def __iter__(self):\n        return self\n"
               "    def __next__(self):\n        return next(self.left)\n\n\n"
               "class Samples:\n    def __init__(self, values):\n        self.values = values\n"
               "    def __iter__(self):\n        return SampleIterator(self.values)\n\n\n"
               "def take_slice(start, stop):\n    # cut the endless stream\n"
               "    stream = count(100, 5)\n    return list(islice(stream, start, stop))\n"})
wrong("8-3", 1, "one shared iterator", {
    "main.py": "from itertools import count, islice\n\n\nclass SampleIterator:\n"
               "    def __init__(self, values):\n        self.values = values\n        self.at = 0\n"
               "    def __iter__(self):\n        return self\n"
               "    def __next__(self):\n        if self.at >= len(self.values):\n"
               "            raise StopIteration\n        self.at += 1\n"
               "        return self.values[self.at - 1]\n\n\nclass Samples:\n"
               "    def __init__(self, values):\n        self.iterator = SampleIterator(values)\n"
               "    def __iter__(self):\n        return self.iterator\n\n\n"
               "def take_slice(start, stop):\n    # cut the endless stream\n"
               "    return list(islice(count(100, 5), start, stop))\n"})
wrong("8-3", 1, "empties the list", {
    "main.py": "from itertools import count, islice\n\n\nclass SampleIterator:\n"
               "    def __init__(self, values):\n        self.values = values\n"
               "    def __iter__(self):\n        return self\n"
               "    def __next__(self):\n        if not self.values:\n"
               "            raise StopIteration\n        return self.values.pop(0)\n\n\n"
               "class Samples:\n    def __init__(self, values):\n        self.values = values\n"
               "    def __iter__(self):\n        return SampleIterator(self.values)\n\n\n"
               "def take_slice(start, stop):\n    # cut the endless stream\n"
               "    return list(islice(count(100, 5), start, stop))\n"})
valid("8-3", 2, "same answer", "4\n[7, 9]\n[]\n[4, 7, 9]\n[10, 20]\n[40, 50]\ndone\n")
wrong("8-3", 2, "count starts again", "4\n[7, 9]\n[]\n[4, 7, 9]\n[10, 20]\n[20, 30]\ndone")
wrong("8-3", 2, "iterator not used up", "4\n[7, 9]\n[7, 9]\n[4, 7, 9]\n[10, 20]\n[40, 50]\ndone")

valid("8-4", 1, "int inside the yield loop over an index", [
    ("        for text in self.readings:\n            yield int(text)",
     "        for index in range(len(self.readings)):\n            yield int(self.readings[index])")])
wrong("8-4", 1, "returns a list iterator", [
    ("        for text in self.readings:\n            yield int(text)",
     "        return iter([int(text) for text in self.readings])")])
wrong("8-4", 1, "lazy is a list too", [
    ("lazy = (value * 2 for value in log)", "lazy = [value * 2 for value in log]")])
valid("8-4", 2, "same answer", "ready\nopen\n1\nmore\n2\n0\n")
wrong("8-4", 2, "runs when made", "open\nready\n1\nmore\n2\n0")
wrong("8-4", 2, "sum counts again", "ready\nopen\n1\nmore\n2\n2")

valid("8-5", 1, "hasattr in read_field, registry filled through cls", {
    "main.py": "class Robot:\n    registry = {}\n\n    def __init_subclass__(cls):\n"
               "        super().__init_subclass__()\n"
               "        cls.registry[cls.__name__] = cls\n\n\ndef make_model(name, sound):\n"
               "    model = type(name, (Robot,), {})\n    model.sound = sound\n"
               "    return model\n\n\ndef tag(cls):\n"
               "    setattr(cls, 'tagged', True)\n    return cls\n\n\ndef read_field(obj, field):\n"
               "    if hasattr(obj, field):\n        return getattr(obj, field)\n"
               "    return 'missing'\n"})
wrong("8-5", 1, "no super call", {
    "main.py": "class Robot:\n    registry = {}\n\n    def __init_subclass__(cls, **kwargs):\n"
               "        Robot.registry[cls.__name__] = cls\n\n\ndef make_model(name, sound):\n"
               "    return type(name, (Robot,), {'sound': sound})\n\n\ndef tag(cls):\n"
               "    cls.tagged = True\n    return cls\n\n\ndef read_field(obj, field):\n"
               "    return getattr(obj, field, 'missing')\n"})
wrong("8-5", 1, "a zero reads as missing", {
    "main.py": "class Robot:\n    registry = {}\n\n    def __init_subclass__(cls, **kwargs):\n"
               "        super().__init_subclass__(**kwargs)\n"
               "        Robot.registry[cls.__name__] = cls\n\n\ndef make_model(name, sound):\n"
               "    return type(name, (Robot,), {'sound': sound})\n\n\ndef tag(cls):\n"
               "    cls.tagged = True\n    return cls\n\n\ndef read_field(obj, field):\n"
               "    return getattr(obj, field, None) or 'missing'\n"})
valid("8-5", 2, "same answer", "ready\nbuilding Bot\nreading\n5\nMeta\n")
wrong("8-5", 2, "property read at build time", "ready\nbuilding Bot\n5\nMeta")
wrong("8-5", 2, "type of Bot taken as type", "ready\nbuilding Bot\nreading\n5\ntype")
valid("8-5", 3, "another order", "23: d\n18: c\n8: b\n2: a")
wrong("8-5", 3, "source and slice swapped", "2: a\n8: b\n18: d\n23: c")
wrong("8-5", 3, "misses the lost batch", "2: a\n18: c\n23: d")

valid("boss-8", 0, "over_limit as a generator loop", {
    "stream/pipeline.py": [("    return (reading for reading in readings if reading.value > limit)",
                            "    for reading in readings:\n        if reading.value > limit:\n"
                            "            yield reading")]})
wrong("boss-8", 0, "parse_stream reads everything first", {
    "stream/pipeline.py": [("    for line in lines:\n", "    for line in list(lines):\n")]})
wrong("boss-8", 0, "last short batch lost", {
    "stream/pipeline.py": [("    if batch:\n        yield batch\n", "")]})
wrong("boss-8", 0, "late-binding question wrong", {
    "gauntlet.py": [("[2, 2, 2]", "[0, 1, 2]")]})

# World 9
valid("9-1", 1, "try/finally around yield, list of jobs by generator", [
    ('    log.append("start")\n    yield log\n    log.append("stop")',
     '    log.append("start")\n    try:\n        yield log\n    finally:\n        log.append("stop")')])
wrong("9-1", 1, "Job not frozen", [("@dataclass(frozen=True)", "@dataclass")])
wrong("9-1", 1, "20 counts as long", [("job.minutes > 20", "job.minutes >= 20")])
valid("9-1", 2, "argues for objects", "I would keep the objects for a factory line, since a "
      "machine has state that changes all the time. The price is that hidden state makes it "
      "harder to test. I would pick pure functions when the same input must always give the "
      "same result.")
valid("9-1", 2, "argues for functions in other words", "Keep the pure functions. You can check "
      "each one alone and nothing changes behind your back. The drawback is extra copying. "
      "Unless the queue is huge and updated constantly, that is fine; then objects win.")
wrong("9-1", 2, "too short", "Functions are easier to test.")
wrong("9-1", 2, "off the subject", "The weather was lovely yesterday and we walked along the "
      "river for a long time, talking about nothing in particular, before going home to eat "
      "dinner and then we all went to bed early that night.")

valid("9-2", 1, "a def for the second listener", [
    ("alarm.subscribe(lambda text: log.append(text.upper()))",
     'def shout(text):\n    """Log in capitals."""\n    log.append(text.upper())\n'
     "alarm.subscribe(shout)")])
wrong("9-2", 1, "alarm writes the log itself", [
    ("        for listener in self.listeners:\n            listener(text)",
     "        log.append(text)\n        for letter in [text]:\n            log.append(letter.upper())")])
wrong("9-2", 1, "newest listener first", [
    ("self.listeners.append(listener)", "self.listeners.insert(0, listener)")])
valid("9-2", 2, "with a comment", "1: b\n2: c  # cohesion\n")
wrong("9-2", 2, "picks the if chain", "1: a\n2: c")
wrong("9-2", 2, "picks loose coupling", "1: b\n2: b")

valid("9-3", 1, "mocks in a list", [
    ("if temperature >= 70:\n        fan.start()\n    else:\n        fan.stop()",
     "if temperature < 70:\n        fan.stop()\n    else:\n        fan.start()")])
wrong("9-3", 1, "edge not fixed", [("temperature >= 70", "temperature > 70")])
wrong("9-3", 1, "never stops the fan", [("    else:\n        fan.stop()\n", "")])
valid("9-3", 2, "with spaces", "1 : b\n\n2 : c\n")
wrong("9-3", 2, "next instead of step", "1: a\n2: c")
wrong("9-3", 2, "thinks the line has run", "1: b\n2: a")

valid("9-4", 1, "counts with += and a plain sum", [("count = count + 1", "count += 1")])
valid("9-4", 1, "generator expression", [
    ("    count = 0\n    for value in readings:\n        if value > limit:\n"
     "            count = count + 1\n    return count",
     "    return sum(value > limit for value in readings)")])
wrong("9-4", 1, "f is kept", [
    ("def count_above(readings, limit):", "def f(a, b):\n    return 0\n"
     "def count_above(readings, limit):")])
wrong("9-4", 1, "at the limit counts", [("value > limit", "value >= limit")])
wrong("9-4", 1, "no docstring", [('    """Return how many readings are above the limit."""\n', "")])
valid("9-4", 2, "a report in other words", "The bug is inside average: the loop overwrites total "
      "on every pass, so the mean is computed from the final reading alone and an overheating "
      "machine could go unnoticed. Change it to total += v. A test with two different numbers "
      "would expose it.")
wrong("9-4", 2, "too short", "Line total = v is wrong.")
wrong("9-4", 2, "says nothing about the fault", "This code looks quite nice to me and I think the "
      "names could be a little longer, maybe the author could also use more blank space between "
      "the lines so that it reads better for people.")
valid("9-4", 3, "another order", "8: b\n4: a")
wrong("9-4", 3, "style only", "4: c\n8: b")
wrong("9-4", 3, "misses the magic number", "4: a")

valid("9-5", 1, "pushes one at a time", [
    ("    queue = list(jobs)\n    heapq.heapify(queue)\n",
     "    queue = []\n    for job in jobs:\n        heapq.heappush(queue, job)\n")])
valid("9-5", 1, "from-import of heappop", [
    ("import heapq\n", "from heapq import heapify, heappop\n"),
    ("heapq.heapify", "heapify"), ("heapq.heappop", "heappop")])
wrong("9-5", 1, "empties the caller's list", [("queue = list(jobs)", "queue = jobs")])
wrong("9-5", 1, "sorted() instead of heappop", [
    ("    queue = list(jobs)\n    heapq.heapify(queue)\n    order = []\n    while queue:\n"
     "        order.append(heapq.heappop(queue)[1])\n",
     "    order = [job[1] for job in sorted(jobs)]\n")])
valid("9-5", 2, "with comments", "1: b\n2: c\n3: b  # halves\n")
wrong("9-5", 2, "nested and sequential mixed up", "1: a\n2: a\n3: b")
wrong("9-5", 2, "search taken as linear", "1: b\n2: c\n3: a")

valid("boss-9", 0, "a loop in alarms, guard with not", {
    "legacy/controller.py": [
        ("    return [value for value in readings if is_hot(value)]",
         "    hot = []\n    for value in readings:\n        if is_hot(value):\n"
         "            hot.append(value)\n    return hot"),
        ("len(values) == 0", "not values")]})
wrong("boss-9", 0, "87 is hot", {
    "legacy/controller.py": [("value > MAX_TEMPERATURE", "value >= MAX_TEMPERATURE")]})
wrong("boss-9", 0, "alarms removes from the list", {
    "legacy/controller.py": [
        ("    return [value for value in readings if is_hot(value)]",
         "    for value in list(readings):\n        if not is_hot(value):\n"
         "            readings.remove(value)\n    return readings")]})
wrong("boss-9", 0, "matches with ==", {
    "legacy/controller.py": [
        ("return normalise_output(expected) == normalise_output(printed)",
         "return normalise_output(expected) == printed")]})

# World 10
valid("10-1", 1, "merge with <= and pop-free indexes", [
    ("        if second[j] < first[i]:\n            merged.append(second[j])\n            j += 1\n"
     "        else:\n            merged.append(first[i])\n            i += 1",
     "        if first[i] <= second[j]:\n            merged.append(first[i])\n            i += 1\n"
     "        else:\n            merged.append(second[j])\n            j += 1")])
wrong("10-1", 1, "uses sorted()", [("print(merge_sort(left + right))", "print(sorted(left + right))")])
wrong("10-1", 1, "the rest is dropped", [("return merged + first[i:] + second[j:]", "return merged")])
valid("10-1", 2, "same answer", "weld 1\ncut 1\npaint 2\nscan 2\n")
wrong("10-1", 2, "not stable", "cut 1\nweld 1\npaint 2\nscan 2")
wrong("10-1", 2, "sorted by name", "cut 1\npaint 2\nscan 2\nweld 1")

valid("10-2", 1, "level by level with a seen set", [
    ("    while queue:\n        node = queue.popleft()\n        for neighbour in graph[node]:\n",
     "    while len(queue) > 0:\n        node = queue.popleft()\n        for neighbour in graph[node]:\n")])
wrong("10-2", 1, "depth first", [("queue.popleft()", "queue.pop()")])
wrong("10-2", 1, "recursive depth first", [
    ("    steps = {start: 0}\n    queue = deque([start])\n    while queue:\n"
     "        node = queue.popleft()\n        for neighbour in graph[node]:\n"
     "            if neighbour not in steps:\n"
     "                steps[neighbour] = steps[node] + 1\n"
     "                queue.append(neighbour)\n",
     "    steps = {}\n    deque()\n\n    def visit(node, depth):\n"
     '        """Walk deeper."""\n'
     "        if node not in steps:\n            steps[node] = depth\n"
     "            for neighbour in graph[node]:\n"
     "                visit(neighbour, depth + 1)\n\n    visit(start, 0)\n")])
wrong("10-2", 1, "counts every visit again", [
    ("            if neighbour not in steps:\n", "            if True:\n")])
valid("10-2", 2, "same answer", "0 0 0\n0 1 1\n1 1 2\n")
wrong("10-2", 2, "walks into the wall", "0 0 0\n1 0 1\n0 1 1\n1 1 2")
wrong("10-2", 2, "diagonal step", "0 0 0\n1 1 1")

valid("10-3", 1, "skips stale entries, infinity default", [
    ("        cost, node = heapq.heappop(queue)\n",
     "        cost, node = heapq.heappop(queue)\n        if cost > best[node]:\n            continue\n"),
    ("other not in best or new < best[other]", 'new < best.get(other, float("inf"))')])
wrong("10-3", 1, "first cost found is kept", [
    ("other not in best or new < best[other]", "other not in best")])
wrong("10-3", 1, "a plain list instead of the heap", [("heapq.heappop(queue)", "queue.pop(0)")])
valid("10-3", 2, "same answer", "2 6\n5 6\n9 12\n")
wrong("10-3", 2, "order of pushing", "2 6\n9 12\n5 6")
wrong("10-3", 2, "cost without the guess", "2 2\n5 5\n9 9")

valid("10-4", 1, "a table of rows", [
    ("    table = [0] * (capacity + 1)\n    for hours, value in jobs:\n"
     "        for room in range(capacity, hours - 1, -1):\n"
     "            table[room] = max(table[room], table[room - hours] + value)\n"
     "    return table[capacity]",
     "    table = [0] * (capacity + 1)\n    for hours, value in jobs:\n"
     "        previous = table[:]\n        for room in range(hours, capacity + 1):\n"
     "            table[room] = max(previous[room], previous[room - hours] + value)\n"
     "    return table[capacity]")])
wrong("10-4", 1, "a job can repeat", [
    ("range(capacity, hours - 1, -1)", "range(hours, capacity + 1)")])
wrong("10-4", 1, "greedy by value", [
    ("    table = [0] * (capacity + 1)\n    for hours, value in jobs:\n"
     "        for room in range(capacity, hours - 1, -1):\n"
     "            table[room] = max(table[room], table[room - hours] + value)\n"
     "    return table[capacity]",
     "    total = 0\n    for hours, value in sorted(jobs, key=lambda job: job[1], reverse=True):\n"
     "        if hours <= capacity:\n            capacity -= hours\n            total += value\n"
     "    return total")])
valid("10-4", 2, "same answer", "[4, 1, 1]\n2\n")
wrong("10-4", 2, "greedy taken as best", "[4, 1, 1]\n3")
wrong("10-4", 2, "greedy picks the threes", "[3, 3]\n2")

valid("10-5", 1, "a machine heap of its own with from-import", [
    ("import heapq\n", "from heapq import heappush, heappop\n"),
    ("heapq.heappush", "heappush"), ("heapq.heappop", "heappop")])
wrong("10-5", 1, "one machine only", [("len(busy) < machines", "len(busy) < 1")])
wrong("10-5", 1, "jobs dealt out in turns", [
    ("    while waiting or busy:\n        while waiting and len(busy) < machines:\n"
     "            heapq.heappush(busy, now + waiting.pop(0))\n        now = heapq.heappop(busy)\n"
     "        done.append(now)\n    return done",
     "    free = [0] * machines\n    for index, duration in enumerate(waiting):\n"
     "        free[index % machines] += duration\n"
     "        heapq.heappush(busy, free[index % machines])\n    while busy:\n"
     "        done.append(heapq.heappop(busy))\n    return done")])
valid("10-5", 2, "same answer", "0 arrive\n1 arrive\n3 done\n4 done\n")
wrong("10-5", 2, "handled in the order pushed", "0 arrive\n3 done\n1 arrive\n4 done")
wrong("10-5", 2, "arrivals never stop", "0 arrive\n1 arrive\n2 arrive\n3 done\n4 done\n5 done")

valid("boss-10", 0, "if chain for the states", {
    "factory/core.py": [
        ("        state = NEXT_STATE.get((state, event), state)",
         "        if (state, event) in NEXT_STATE:\n            state = NEXT_STATE[(state, event)]"),
        ("speed = speed + gain * (target - speed)", "speed += gain * (target - speed)")]})
wrong("boss-10", 0, "stop turns anything off", {
    "factory/core.py": [("        state = NEXT_STATE.get((state, event), state)",
                         '        state = NEXT_STATE.get((state, event), state)\n'
                         '        if event == "stop":\n            state = "OFF"')]})
wrong("boss-10", 0, "reset turns anything off", {
    "factory/core.py": [("        state = NEXT_STATE.get((state, event), state)",
                         '        state = NEXT_STATE.get((state, event), state)\n'
                         '        if event == "reset":\n            state = "OFF"')]})
wrong("boss-10", 0, "a job can repeat", {
    "factory/core.py": [("range(capacity, hours - 1, -1)", "range(hours, capacity + 1)")]})
