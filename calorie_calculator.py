#!/usr/bin/env python3
"""
Food Calorie Calculator
-----------------------
Track daily food intake and calories with a simple command-line interface.
"""

from dataclasses import dataclass, field
from typing import Optional
import json
import os

# ── Built-in food database ─────────────────────────────────────────────────────
FOOD_DATABASE: dict[str, float] = {
    # Fruits
    "apple": 95,
    "banana": 105,
    "orange": 62,
    "grapes (1 cup)": 104,
    "strawberries (1 cup)": 49,
    "watermelon (1 cup)": 46,
    "mango": 201,
    # Vegetables
    "broccoli (1 cup)": 55,
    "carrot": 25,
    "spinach (1 cup)": 7,
    "potato (medium)": 161,
    "tomato": 22,
    "cucumber": 16,
    # Proteins
    "chicken breast (100g)": 165,
    "egg": 78,
    "beef steak (100g)": 271,
    "salmon (100g)": 208,
    "tuna (100g)": 132,
    "tofu (100g)": 76,
    "lentils (1 cup cooked)": 230,
    # Grains & Carbs
    "white rice (1 cup cooked)": 206,
    "brown rice (1 cup cooked)": 216,
    "pasta (1 cup cooked)": 220,
    "white bread (1 slice)": 79,
    "whole wheat bread (1 slice)": 69,
    "oatmeal (1 cup cooked)": 166,
    # Dairy
    "whole milk (1 cup)": 149,
    "skim milk (1 cup)": 83,
    "cheddar cheese (1 oz)": 113,
    "greek yogurt (1 cup)": 100,
    "butter (1 tbsp)": 102,
    # Snacks & Others
    "almonds (1 oz)": 164,
    "peanut butter (2 tbsp)": 188,
    "dark chocolate (1 oz)": 170,
    "cola (12 oz)": 140,
    "orange juice (1 cup)": 112,
    "coffee (black)": 2,
    "pizza (1 slice)": 285,
    "burger (plain)": 354,
    "french fries (medium)": 365,
}


@dataclass
class FoodEntry:
    name: str
    calories: float
    servings: float = 1.0

    @property
    def total_calories(self) -> float:
        return self.calories * self.servings


@dataclass
class DailyLog:
    entries: list[FoodEntry] = field(default_factory=list)

    @property
    def total_calories(self) -> float:
        return sum(e.total_calories for e in self.entries)

    def add(self, entry: FoodEntry) -> None:
        self.entries.append(entry)

    def remove(self, index: int) -> Optional[FoodEntry]:
        if 0 <= index < len(self.entries):
            return self.entries.pop(index)
        return None

    def clear(self) -> None:
        self.entries.clear()


# ── Display helpers ────────────────────────────────────────────────────────────
DIVIDER = "─" * 55
BOLD   = "\033[1m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
RED    = "\033[91m"
CYAN   = "\033[96m"
RESET  = "\033[0m"

def color(text: str, code: str) -> str:
    """Wrap text in ANSI color if terminal supports it."""
    return f"{code}{text}{RESET}" if os.isatty(1) else text


def header(title: str) -> None:
    print(f"\n{DIVIDER}")
    print(color(f"  {title}", BOLD))
    print(DIVIDER)


def calorie_bar(consumed: float, goal: float, width: int = 30) -> str:
    """Return a simple ASCII progress bar."""
    ratio = min(consumed / goal, 1.0) if goal > 0 else 0
    filled = int(ratio * width)
    bar = "█" * filled + "░" * (width - filled)
    pct = ratio * 100
    bar_color = GREEN if pct < 75 else YELLOW if pct < 100 else RED
    return f"[{color(bar, bar_color)}] {pct:5.1f}%"


# ── Core functions ─────────────────────────────────────────────────────────────

def search_food(query: str) -> list[tuple[str, float]]:
    """Return matching foods from the database (case-insensitive partial match)."""
    q = query.lower()
    return [(name, cal) for name, cal in FOOD_DATABASE.items() if q in name.lower()]


def show_food_list() -> None:
    """Display the full built-in food database in columns."""
    header("📋  Built-in Food Database")
    items = sorted(FOOD_DATABASE.items())
    col_w = 35
    for i, (name, cal) in enumerate(items):
        label = f"{name:<{col_w}} {cal:>5.0f} kcal"
        end = "\n" if (i + 1) % 2 == 0 else "  "
        print(label, end=end)
    if len(items) % 2:
        print()


def show_log(log: DailyLog, goal: float) -> None:
    """Print today's food log with a calorie summary."""
    header("📝  Today's Food Log")
    if not log.entries:
        print("  (no entries yet — use option 1 to add food)")
        return
    print(f"  {'#':<4} {'Food':<30} {'Serv':>5} {'Cal/srv':>8} {'Total':>8}")
    print(f"  {'─'*4} {'─'*30} {'─'*5} {'─'*8} {'─'*8}")
    for i, e in enumerate(log.entries, 1):
        print(f"  {i:<4} {e.name:<30} {e.servings:>5.2f} {e.calories:>8.1f} {e.total_calories:>8.1f}")
    print()
    total = log.total_calories
    remaining = goal - total
    remaining_color = GREEN if remaining >= 0 else RED
    print(f"  Calories consumed : {color(f'{total:.1f}', BOLD)}")
    print(f"  Daily goal        : {goal:.1f}")
    print(f"  Remaining         : {color(f'{remaining:.1f}', remaining_color)}")
    print(f"\n  {calorie_bar(total, goal)}\n")


def add_food(log: DailyLog) -> None:
    """Interactive flow to add a food item to the log."""
    header("➕  Add Food")
    print("  Enter a food name (or part of it) to search:\n")
    query = input("  Search: ").strip()
    if not query:
        return

    results = search_food(query)

    if not results:
        print(f"\n  No match for '{query}'.")
        print("  You can add it manually.\n")
        name = query
        try:
            cal = float(input(f"  Calories per serving for '{name}': "))
        except ValueError:
            print("  Invalid number. Cancelled.")
            return
    else:
        print(f"\n  Found {len(results)} result(s):\n")
        for i, (name, cal) in enumerate(results, 1):
            print(f"  {i:>3}. {name:<35} {cal:>6.0f} kcal")
        print()
        raw = input("  Pick a number (or 0 to cancel): ").strip()
        if not raw.isdigit() or int(raw) == 0 or int(raw) > len(results):
            print("  Cancelled.")
            return
        name, cal = results[int(raw) - 1]

    try:
        servings_raw = input(f"  Servings (default 1): ").strip() or "1"
        servings = float(servings_raw)
        if servings <= 0:
            raise ValueError
    except ValueError:
        print("  Invalid serving count. Using 1.")
        servings = 1.0

    entry = FoodEntry(name=name, calories=cal, servings=servings)
    log.add(entry)
    print(color(f"\n  ✓ Added: {entry.name} × {servings} = {entry.total_calories:.1f} kcal", GREEN))


def remove_food(log: DailyLog) -> None:
    """Remove an entry from the log by number."""
    header("🗑️  Remove Food Entry")
    if not log.entries:
        print("  Nothing to remove.")
        return
    show_log(log, goal=0)
    raw = input("  Enter entry number to remove (0 to cancel): ").strip()
    if not raw.isdigit() or int(raw) == 0:
        print("  Cancelled.")
        return
    removed = log.remove(int(raw) - 1)
    if removed:
        print(color(f"\n  ✓ Removed: {removed.name}", YELLOW))
    else:
        print("  Invalid number.")


def set_goal() -> float:
    """Prompt the user for a daily calorie goal."""
    header("🎯  Set Daily Calorie Goal")
    print("  Common targets:")
    print("    • Weight loss  : ~1 500 – 1 800 kcal")
    print("    • Maintenance  : ~2 000 – 2 500 kcal")
    print("    • Weight gain  : ~2 500 – 3 500 kcal\n")
    raw = input("  Your daily goal (kcal): ").strip()
    try:
        goal = float(raw)
        if goal <= 0:
            raise ValueError
        print(color(f"\n  ✓ Goal set to {goal:.0f} kcal/day", GREEN))
        return goal
    except ValueError:
        print("  Invalid input — keeping previous goal.")
        return 0.0


def nutrition_summary(log: DailyLog, goal: float) -> None:
    """Show a brief nutritional summary and advice."""
    header("📊  Nutritional Summary")
    total = log.total_calories
    if goal > 0:
        ratio = total / goal
        if ratio < 0.5:
            advice = color("You're well under your goal. Remember to eat enough!", CYAN)
        elif ratio < 0.9:
            advice = color("Great job — on track for the day.", GREEN)
        elif ratio <= 1.0:
            advice = color("Almost at your goal. Choose the next meal carefully.", YELLOW)
        else:
            advice = color("You've exceeded your goal. Consider lighter options next meal.", RED)
        print(f"  Consumed : {total:.1f} kcal  ({ratio*100:.1f}% of goal)")
        print(f"  Goal     : {goal:.1f} kcal")
        print(f"\n  {advice}\n")
    else:
        print(f"  Consumed : {total:.1f} kcal")
        print("  (Set a daily goal via option 4 to see progress)\n")

    # Macro estimate (rough: assume typical mixed diet ratios for demo)
    print("  ─ Macronutrient estimate (approximate) ─")
    print(f"  Carbohydrates  ~{total * 0.50 / 4:>6.1f} g  (50% of calories)")
    print(f"  Protein        ~{total * 0.25 / 4:>6.1f} g  (25% of calories)")
    print(f"  Fat            ~{total * 0.25 / 9:>6.1f} g  (25% of calories)")
    print("\n  * These are estimates based on an average diet distribution.")


# ── Main loop ──────────────────────────────────────────────────────────────────

def main() -> None:
    print(color("\n╔══════════════════════════════════════════════╗", CYAN))
    print(color("║        🥗  Food Calorie Calculator           ║", CYAN))
    print(color("╚══════════════════════════════════════════════╝", CYAN))

    log  = DailyLog()
    goal = 2000.0   # sensible default

    menu = {
        "1": ("Add food to today's log",     lambda: add_food(log)),
        "2": ("View today's log",            lambda: show_log(log, goal)),
        "3": ("Remove a log entry",          lambda: remove_food(log)),
        "4": ("Set daily calorie goal",      lambda: _set_goal()),
        "5": ("View nutritional summary",    lambda: nutrition_summary(log, goal)),
        "6": ("Browse food database",        show_food_list),
        "7": ("Clear today's log",           lambda: _clear()),
        "0": ("Exit",                        None),
    }

    def _set_goal() -> None:
        nonlocal goal
        new = set_goal()
        if new > 0:
            goal = new

    def _clear() -> None:
        confirm = input("\n  Clear all entries? (y/N): ").strip().lower()
        if confirm == "y":
            log.clear()
            print(color("  ✓ Log cleared.", YELLOW))

    while True:
        print(f"\n{DIVIDER}")
        print(color("  MENU", BOLD))
        print(DIVIDER)
        for key, (label, _) in menu.items():
            marker = color("▸", CYAN)
            print(f"  {marker} {key}. {label}")
        total = log.total_calories
        print(f"\n  Today so far: {color(f'{total:.1f} kcal', BOLD)} / goal {goal:.0f} kcal")
        print(DIVIDER)

        choice = input("  Choose an option: ").strip()
        if choice == "0":
            print(color("\n  Goodbye — stay healthy! 🥦\n", GREEN))
            break
        elif choice in menu:
            _, action = menu[choice]
            action()
        else:
            print("  Unknown option. Please try again.")


if __name__ == "__main__":
    main()
