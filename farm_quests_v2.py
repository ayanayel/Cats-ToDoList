#!/usr/bin/env python3
"""
FARM QUESTS v2 - a Stardew-style to-do list for the terminal.

Run it:   python farm_quests_v2.py        (Python 3.7+, no installs needed)

  - Menu runs inside a while loop, input() in / print() out
  - Quests grow like crops: seed -> sprout -> ripe (by how many days old they are)
  - Harvest one or many quests at once (example: 1 3 4)
  - Saves to farm_quests.json (next to this file) so nothing is lost
  - Pixel-art cat walks across the terminal
"""

import json
import os
import random
import shutil
import sys
import time
from datetime import date, timedelta

SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "farm_quests.json")
GOLD_PER_HARVEST = 10
MAX_QUEST_LENGTH = 60

# Make sure box/block characters print on Windows consoles too.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# ---------------------------------------------------------------
# Colours (ANSI). os.system("") switches ANSI on in Windows 10+.
# ---------------------------------------------------------------
os.system("")
RESET = "\033[0m"
BOLD = "\033[1m"
TRUECOLOR = (
    os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit")
    or os.name == "nt"
    or "WT_SESSION" in os.environ
)


def _to256(r, g, b):
    return 16 + 36 * round(r / 255 * 5) + 6 * round(g / 255 * 5) + round(b / 255 * 5)


def fg(r, g, b):
    return f"\033[38;2;{r};{g};{b}m" if TRUECOLOR else f"\033[38;5;{_to256(r, g, b)}m"


def bg(r, g, b):
    return f"\033[48;2;{r};{g};{b}m" if TRUECOLOR else f"\033[48;5;{_to256(r, g, b)}m"


GOLD = fg(255, 217, 74)
GREEN = fg(122, 193, 66)
BROWN = fg(201, 149, 77)
CREAM = fg(255, 241, 201)
PINK = fg(255, 107, 157)
DIM = fg(160, 140, 110)

# ---------------------------------------------------------------
# Pixel cat. Each letter is a colour, each pixel is 2 spaces wide.
# ---------------------------------------------------------------
CAT = [
    "........k...k.",
    "........kkkkkk",
    "kk......kgogok",
    "k.......koppok",
    ".kooooooooook.",
    "kodoodoodoodok",
    ".kooooooooook.",
]
CAT_LEGS = ["..kk..kk.kk.kk", "...kk.kk.kk.kk"]
CAT_PALETTE = {
    "k": (43, 27, 58),
    "o": (255, 159, 67),
    "d": (229, 131, 43),
    "g": (62, 224, 107),
    "p": (255, 107, 157),
}
CAT_HEIGHT = len(CAT) + 1
CAT_WIDTH = len(CAT[0]) * 2


def sprite_lines(frame, facing_right):
    """Turn the cat grid into coloured terminal lines."""
    rows = CAT + [CAT_LEGS[frame]]
    lines = []
    for row in rows:
        if not facing_right:
            row = row[::-1]  # mirror the cat
        line = ""
        for ch in row:
            if ch == ".":
                line += "  "
            else:
                line += bg(*CAT_PALETTE[ch]) + "  " + RESET
        lines.append(line)
    return lines


def walk_cat(steps=26, quote=None):
    """Animate the cat walking across the screen (a while loop draws each frame)."""
    width = shutil.get_terminal_size((80, 24)).columns
    quote_line = f"{GOLD}  Cat:{RESET} {CREAM}\"{quote}\"{RESET}" if quote else None

    # If output is not a real terminal (piped to a file), skip the animation.
    if not sys.stdout.isatty():
        if quote_line:
            print(quote_line)
        return

    max_offset = max(0, min(width - CAT_WIDTH - 2, 46))
    facing_right = random.choice([True, False])

    sys.stdout.write("\033[?25l")  # hide cursor
    try:
        sys.stdout.write("\n" * CAT_HEIGHT)  # make room for the cat
        i = 0
        while i < steps:
            offset = int(i * max_offset / max(steps - 1, 1))
            if not facing_right:
                offset = max_offset - offset
            sys.stdout.write(f"\033[{CAT_HEIGHT}A")  # jump back up
            for line in sprite_lines(i % 2, facing_right):
                sys.stdout.write("\r\033[K" + " " * offset + line + "\n")
            sys.stdout.flush()
            time.sleep(0.07)
            i += 1
    finally:
        # Always give the cursor back, even if you press Ctrl+C mid-walk.
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()

    print(GREEN + "\u2584" * (width - 1) + RESET)  # grass line under the cat
    if quote_line:
        print(quote_line)


# ---------------------------------------------------------------
# Safe input: Ctrl+C or Ctrl+D anywhere just leaves the game politely.
# ---------------------------------------------------------------
class LeaveGame(Exception):
    pass


def ask(prompt):
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        raise LeaveGame


# ---------------------------------------------------------------
# Saving and loading
# ---------------------------------------------------------------
def today():
    return date.today()


def parse_date(text, fallback):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return fallback


def load_data():
    data = {"tasks": [], "gold": 0, "start": today().isoformat()}
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
        if not isinstance(saved, dict):
            return data

        data["gold"] = int(saved.get("gold", 0))

        # Quests: new format is {"text", "planted"}; v1 saved plain strings.
        for item in saved.get("tasks", []):
            if isinstance(item, dict) and item.get("text"):
                data["tasks"].append({
                    "text": str(item["text"])[:MAX_QUEST_LENGTH],
                    "planted": parse_date(item.get("planted"), today()).isoformat(),
                })
            elif isinstance(item, str) and item.strip():
                data["tasks"].append({"text": item.strip()[:MAX_QUEST_LENGTH],
                                      "planted": today().isoformat()})

        # Calendar: v2 stores a start date, v1 stored a launch counter.
        if "start" in saved:
            data["start"] = parse_date(saved["start"], today()).isoformat()
        elif "day" in saved:
            data["start"] = (today() - timedelta(days=max(int(saved["day"]) - 1, 0))).isoformat()
    except (FileNotFoundError, ValueError, TypeError, OSError):
        pass
    return data


def save_data(data):
    """Write to a temp file first, then swap it in, so a crash can't corrupt the save."""
    tmp = SAVE_FILE + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp, SAVE_FILE)
    except OSError:
        print(DIM + "  (could not save your progress)" + RESET)


# ---------------------------------------------------------------
# Game helpers
# ---------------------------------------------------------------
def calendar(data):
    seasons = ["Spring", "Summer", "Fall", "Winter"]
    start = parse_date(data["start"], today())
    day = max((today() - start).days + 1, 1)
    return seasons[((day - 1) // 28) % 4], (day - 1) % 28 + 1


def farmer_title(gold):
    if gold >= 500:
        return "Legendary Farmer"
    if gold >= 200:
        return "Master Farmer"
    if gold >= 50:
        return "Seasoned Farmer"
    return "Rookie Farmer"


def growth(task):
    """Return (label, colour) for how old a quest is."""
    age = (today() - parse_date(task["planted"], today())).days
    if age <= 0:
        return "seed  ", DIM
    if age <= 2:
        return "sprout", GREEN
    return "ripe  ", GOLD


# ---------------------------------------------------------------
# Screens
# ---------------------------------------------------------------
def banner(data):
    season, day = calendar(data)
    line = "  FARM QUESTS  "
    print()
    print(BROWN + "\u2554" + "\u2550" * len(line) + "\u2557" + RESET)
    print(BROWN + "\u2551" + RESET + BOLD + GOLD + line + RESET + BROWN + "\u2551" + RESET)
    print(BROWN + "\u255a" + "\u2550" * len(line) + "\u255d" + RESET)
    print(f"{CREAM}  {season} {day}{RESET}   {GOLD}{data['gold']}g{RESET}   "
          f"{DIM}{farmer_title(data['gold'])}{RESET}")


def show_tasks(data):
    tasks = data["tasks"]
    print()
    if not tasks:
        print(DIM + "  The field is empty. Plant a quest!" + RESET)
        return
    print(BROWN + "  Crops growing:" + RESET)
    i = 0
    while i < len(tasks):
        label, colour = growth(tasks[i])
        print(f"  {GOLD}{i + 1:>2}.{RESET} {colour}[{label}]{RESET} {CREAM}{tasks[i]['text']}{RESET}")
        i += 1
    ripe = sum(1 for t in tasks if growth(t)[0].strip() == "ripe")
    print(DIM + f"  {len(tasks)} total, {ripe} ripe" + RESET)


def add_tasks(data):
    print(DIM + "  Type a quest and press Enter. Press Enter on an empty line to stop." + RESET)
    added = 0
    while True:
        text = ask(f"  {GREEN}Plant >{RESET} ")
        if text == "":
            break
        if len(text) > MAX_QUEST_LENGTH:
            text = text[:MAX_QUEST_LENGTH]
            print(DIM + f"    (shortened to {MAX_QUEST_LENGTH} characters)" + RESET)
        data["tasks"].append({"text": text, "planted": today().isoformat()})
        added += 1
        print(DIM + f"    planted: {text}" + RESET)
    if added:
        save_data(data)
        walk_cat(quote=random.choice(["Planted!", "Nice seeds!", "Grow, grow!", "Mrrp!"]))
    else:
        print(DIM + "  Nothing planted." + RESET)


def parse_numbers(raw, limit):
    """'1 3, 4' -> [1, 3, 4]. Returns None if anything is not a valid number."""
    numbers = []
    for part in raw.replace(",", " ").split():
        if not part.isdigit() or not 1 <= int(part) <= limit:
            return None
        if int(part) not in numbers:
            numbers.append(int(part))
    return numbers or None


def harvest_task(data):
    tasks = data["tasks"]
    if not tasks:
        print(DIM + "  Nothing to harvest yet." + RESET)
        return
    show_tasks(data)

    while True:
        raw = ask(f"\n  {PINK}Harvest which number(s)?{RESET} (example: 2 or 1 3 4, Enter to cancel) > ")
        if raw == "":
            print(DIM + "  Cancelled." + RESET)
            return
        numbers = parse_numbers(raw, len(tasks))
        if numbers:
            break
        print(f"  Please type numbers from 1 to {len(tasks)}.")

    harvested = []
    for number in sorted(numbers, reverse=True):  # remove from the end so numbers stay valid
        harvested.append(tasks.pop(number - 1)["text"])
    harvested.reverse()

    earned = GOLD_PER_HARVEST * len(harvested)
    data["gold"] += earned
    save_data(data)
    for text in harvested:
        print(f"  {GREEN}Harvested:{RESET} {CREAM}{text}{RESET}")
    print(f"  {GOLD}+{earned}g{RESET}  (total {data['gold']}g)")
    walk_cat(quote=random.choice(["Cha-ching!", "Good farmer!", "Yeet!", "Harvest time!"]))
    if not tasks:
        print(f"  {GOLD}All crops harvested! Take a nap, farmer.{RESET}")


def pet_cat():
    walk_cat(quote=random.choice([
        "Purrrr", "Feed me", "Zoomies!", "*stares at crops*",
        "Water the plants!", "Nap time?", "Chasing a butterfly",
    ]))


def show_menu():
    print()
    print(f"  {GOLD}1{RESET}) Plant new quests")
    print(f"  {GOLD}2{RESET}) Harvest quests (remove)")
    print(f"  {GOLD}3{RESET}) Show my quests")
    print(f"  {GOLD}4{RESET}) Pet the cat")
    print(f"  {GOLD}5{RESET}) Quit")


# ---------------------------------------------------------------
# Main program: the menu lives inside a while loop
# ---------------------------------------------------------------
def main():
    data = load_data()
    save_data(data)

    banner(data)
    walk_cat(quote="Welcome back to the farm!")

    try:
        running = True
        while running:
            show_menu()
            choice = ask(f"\n  {CREAM}Choose 1-5 >{RESET} ")

            if choice == "1":
                add_tasks(data)
            elif choice == "2":
                harvest_task(data)
            elif choice == "3":
                show_tasks(data)
            elif choice == "4":
                pet_cat()
            elif choice == "5":
                running = False
            else:
                print(f"  {PINK}Please type a number from 1 to 5.{RESET}")
    except LeaveGame:
        pass
    finally:
        save_data(data)  # always save, even on Ctrl+C

    walk_cat(quote="See you tomorrow, farmer!")
    print(f"  {GOLD}Saved. You have {data['gold']}g.{RESET}\n")


if __name__ == "__main__":
    main()
