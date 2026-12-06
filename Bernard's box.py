import argparse
import random
import sys

BOXES = {
    1: ("S", "S"),  # Box 1: Silver - Silver
    2: ("G", "S"),  # Box 2: Gold - Silver
    3: ("G", "G"),  # Box 3: Gold - Gold
}


def ask_positive_int(prompt: str, default: int, max_val: int | None = None) -> int:
    while True:
        try:
            raw = input(prompt).strip()
        except EOFError:
            print(f"\nNo interactive input detected; using default: {default}")
            return default

        if raw == "":
            return default
        try:
            value = int(raw)
            if value <= 0:
                print("Please enter a number greater than 0.")
                continue
            if max_val is not None and value > max_val:
                print(f"Please enter a number up to {max_val:,} so it runs smoothly.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number (or press Enter for default).")


def ask_yes_no(prompt: str, default: bool = False) -> bool:
    hint = "Y/n" if default else "y/N"
    while True:
        try:
            raw = input(f"{prompt} [{hint}]: ").strip().lower()
        except EOFError:
            print(f"\nNo interactive input detected; using default: {'y' if default else 'n'}")
            return default

        if raw == "":
            return default
        if raw in ("y", "yes"):
            return True
        if raw in ("n", "no"):
            return False
        print("Please type 'y' or 'n'.")


def ask_probability_guess(prompt: str) -> float | None:
    while True:
        try:
            raw = input(prompt).strip().replace("%", "")
        except EOFError:
            print("\nNo interactive input detected; skipping guess.")
            return None

        if raw == "":
            return None
        try:
            if "/" in raw:
                num_str, den_str = raw.split("/", 1)
                num, den = float(num_str), float(den_str)
                if den == 0:
                    print("Denominator cannot be zero.")
                    continue
                val = (num / den) * 100
            else:
                val = float(raw)
                # Treat decimals <= 1 (like 0.5 or 0.67) as probabilities and convert to %
                if 0 <= val <= 1:
                    val *= 100

            if 0 <= val <= 100:
                return val
            print("Please enter a percentage between 0 and 100 (or a fraction like 1/2 or 2/3).")
        except ValueError:
            print("Invalid format. Enter a percentage (e.g., 50), decimal (0.5), or fraction (1/2).")


def print_problem_intro() -> None:
    print("=" * 68)
    print("BERTRAND'S BOX PARADOX")
    print("=" * 68)
    print(
        "Imagine three identical boxes:\n"
        "  • Box 1 (SS): contains two Silver coins\n"
        "  • Box 2 (GS): contains one Gold coin and one Silver coin\n"
        "  • Box 3 (GG): contains two Gold coins\n\n"
        "You pick one box completely at random, reach in without looking, and\n"
        "pull out ONE coin. Suppose that coin turns out to be GOLD (G).\n"
        "What is the probability that the OTHER coin remaining in that same\n"
        "box is ALSO Gold?\n"
    )
    print("-" * 68)


def run_simulation(trials: int, store_records: bool = False) -> dict:
    records = []
    chosen_gold_count = 0
    other_is_gold_when_chosen_gold = 0
    both_gold_count = 0
    other_is_gold_overall = 0

    for _ in range(trials):
        box_no = random.randint(1, 3)
        coins = BOXES[box_no]

        coin_index = random.randint(0, 1)
        position = "First" if coin_index == 0 else "Second"
        chosen_coin = coins[coin_index]
        other_coin = coins[1 - coin_index]

        if store_records:
            records.append(
                {
                    "box_no": box_no,
                    "position": position,
                    "chosen_coin": chosen_coin,
                    "other_coin": other_coin,
                }
            )

        if chosen_coin == "G":
            chosen_gold_count += 1
            if other_coin == "G":
                other_is_gold_when_chosen_gold += 1
                both_gold_count += 1

        if other_coin == "G":
            other_is_gold_overall += 1

    conditional_pct = (
        (other_is_gold_when_chosen_gold / chosen_gold_count) * 100
        if chosen_gold_count > 0
        else 0.0
    )
    both_gold_pct = (both_gold_count / trials) * 100
    unconditional_other_gold_pct = (other_is_gold_overall / trials) * 100

    return {
        "trials": trials,
        "chosen_gold_count": chosen_gold_count,
        "other_is_gold_when_chosen_gold": other_is_gold_when_chosen_gold,
        "conditional_pct": conditional_pct,
        "both_gold_pct": both_gold_pct,
        "unconditional_other_gold_pct": unconditional_other_gold_pct,
        "records": records,
    }


def print_records(records: list[dict], count: int) -> None:
    if not records:
        return
    show = min(count, len(records))
    print(f"\nShowing first {show} trial records:")
    print(f"{'Box no.':<10} {'First/Second':<14} {'Chosen':<10} {'Other':<10}")
    print("-" * 48)
    for row in records[:show]:
        print(
            f"{row['box_no']:<10} {row['position']:<14} "
            f"{row['chosen_coin']:<10} {row['other_coin']:<10}"
        )


def print_summary_and_explanation(stats: dict, user_guess: float | None) -> None:
    print("\n" + "=" * 68)
    print("SIMULATION RESULTS")
    print("=" * 68)
    print(f"Total runs (x):                                {stats['trials']:,}")
    print(f"Times chosen coin is G:                        {stats['chosen_gold_count']:,}")
    print(f"Times other coin is G (given chosen is G):     {stats['other_is_gold_when_chosen_gold']:,}")
    print("-" * 68)
    print(f"1. P(Other is G | Chosen is G):  {stats['conditional_pct']:6.2f}%   (Theoretical: 66.67% or 2/3)")
    print(f"2. P(Chosen is G & Other is G):  {stats['both_gold_pct']:6.2f}%   (Theoretical: 33.33% or 1/3)")
    print(f"3. P(Other is G | All x runs):   {stats['unconditional_other_gold_pct']:6.2f}%   (Theoretical: 50.00% or 1/2)")

    if user_guess is not None:
        diff = abs(user_guess - stats["conditional_pct"])
        print("-" * 68)
        print(f"Your guess: {user_guess:.2f}% | Simulation result: {stats['conditional_pct']:.2f}% (difference: {diff:.2f}%)")
        if abs(user_guess - 50.0) < 2.0:
            print("You guessed ~50% (1/2) — the exact trap almost everyone falls into at first!")
        elif abs(user_guess - 66.67) < 2.5:
            print("Spot on! You avoided the 50% trap and nailed the 2/3 conditional probability.")

    print("\n" + "=" * 68)
    print("WHAT EACH NUMBER ACTUALLY MEANS")
    print("=" * 68)
    print(
        "1. P(Other is G | Chosen is G) -> ~66.67% (The actual answer to the paradox)\n"
        "   Out of the 6 equally likely coins you could draw first, 3 are Gold: \n"
        "   two in Box 3 (GG) and one in Box 2 (GS). Once you pick the first coin and see\n"
        "   a Gold coin, you are in one of those 3 cases — and 2 of them belong to\n"
        "   Box 3 (GG), which leaves another Gold coin behind, hence satisfying the\n"
        "   condition.\n"
        "   So the odds are 2/3, not 1/2.\n\n"
        "   Commonly picked answers \n\n"
        "2. P(Chosen is G & Other is G) -> ~33.33% (Joint probability across all runs)\n"
        "   This divides 'both coins are Gold' by ALL x trials instead of filtering to\n"
        "   trials where the first coin was Gold. Both coins are Gold only when you\n"
        "   pick Box 3 (GG) from the start, which happens 1 out of 3 times (33.33%).\n\n"
        "3. P(Other is G | All x runs) -> ~50.00% (Unconditional probability  - Most\n"
        "   guessed)\n "
        "   This ignores what your first coin was and simply asks how often the second\n"
        "   coin is Gold across every trial. Since 3 of the 6 total coins are Gold and\n"
        "   both slots in a box are symmetric, the second coin is Gold half the time.\n\n"
        
        "   The most common reason this is picked is when the coin picked is Gold only \n"
        "   two boxes remain, and hence 50% probabiltiy. However this is wrong since the\n"
        "   box with 2 Gold coins is more likely to be picked if the drawn coin is Gold\n"
        "   i.e. if the coin that comes out is Gold, its more likely the coin has been \n"
        "   picked from the GG box. Hence the probabilty is 2/3 not 1/2"
    )


def parse_args():
    parser = argparse.ArgumentParser(description="Bertrand's Box Problem Simulator")
    parser.add_argument("--trials", type=int, default=100_000, help="Number of trials to run")
    parser.add_argument("--rows", type=int, default=10, help="Number of sample rows to display")
    parser.add_argument("--guess", type=float, default=None, help="Optional probability guess in %")
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Run directly using command-line arguments without waiting for stdin",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    print_problem_intro()

    if args.non_interactive or not sys.stdin.isatty():
        user_guess = args.guess
        trials = max(1, min(args.trials, 10_000_000))
        show_table = args.rows > 0
        rows_to_show = max(0, min(args.rows, trials, 1_000))
    else:
        user_guess = ask_probability_guess(
            "What is your guess for the probability? (e.g. 50%, 0.5, or 2/3, or Enter to skip): "
        )
        trials = ask_positive_int(
            "How many trials (x) do you want to run? [default 100000 ; Recommended to run a minimum of 5000 ]: ",
            default=100_000,
            max_val=10_000_000,
        )
        show_table = ask_yes_no("Do you want to view sample trial records?", default=True)
        rows_to_show = 0
        if show_table:
            rows_to_show = ask_positive_int(
                "How many sample rows should be displayed? [default 10]: ",
                default=10,
                max_val=min(trials, 1_000),
            )

    stats = run_simulation(trials=trials, store_records=show_table)
    print_records(stats["records"], rows_to_show)
    print_summary_and_explanation(stats, user_guess)


if __name__ == "__main__":
    main()
