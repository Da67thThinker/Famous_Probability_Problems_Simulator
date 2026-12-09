import random

DOORS = ["Door_1", "Door_2", "Door_3"]


def print_intro():
    print("=" * 70)
    print("WELCOME TO THE MONTY HALL PROBLEM SIMULATOR")
    print("=" * 70)
    print(
        "\nTHE PROBLEM:\n"
        "Imagine you are on a game show with three closed doors: Door_1, Door_2, and Door_3.\n"
        "Behind ONE door is a brand-new car. Behind the OTHER TWO doors are goats.\n"
        "  1. You pick one door at random.\n"
        "  2. The host (who knows where the car is) opens one of the other two doors\n"
        "     to reveal a goat—never your door and never the car.\n"
        "  3. The host then asks: Do you want to STAY with your first choice, or SWITCH\n"
        "     to the remaining closed door?\n"
    )
    print("-" * 70)


def run_simulation(car_door, strategy, trials=100_000):
    """
    Runs the Monty Hall experiment for a given strategy ('switch' or 'stay').
    Returns total wins and the first 5 sample runs.
    """
    wins = 0
    samples = []

    for i in range(trials):
        contestant_pick = random.choice(DOORS)

        # Host opens a door that is neither the contestant's pick nor the car
        host_options = [
            door for door in DOORS if door != contestant_pick and door != car_door
        ]
        host_open = random.choice(host_options)

        if strategy == "switch":
            final_choice = [
                door for door in DOORS if door != contestant_pick and door != host_open
            ][0]
            action_label = "Switch"
        else:
            final_choice = contestant_pick
            action_label = "Stay"

        won = final_choice == car_door
        if won:
            wins += 1

        if i < 5:
            result_text = f"{action_label} ({'Won' if won else 'Lost'})"
            samples.append((contestant_pick, host_open, result_text))

    return wins, samples


def display_results(title, samples, wins, trials):
    print(f"\n{title}")
    print(f"{'Contestant\'s selection':<26} {'Host\'s selection':<20} {'Switch/Stay'}")
    print("-" * 64)
    for contestant_pick, host_open, result_text in samples:
        print(f"{contestant_pick:<26} {host_open:<20} {result_text}")

    win_rate = (wins / trials) * 100
    print(f"\nResult: Won {wins:,} out of {trials:,} times ({win_rate:.2f}% win rate)")
    print("-" * 64)


def print_explanation(guess):
    print("\n" + "=" * 70)
    print("THE VERDICT & WHY IT IS NOT 50/50")
    print("=" * 70)

    if guess == "switch":
        print("Spot on! Your guess was right—switching is the winning strategy.\n")
    else:
        print(
            f"You guessed '{guess}', which is what most people instinctively think!\n"
            "As the simulations show, switching actually wins twice as often as staying.\n"
        )

    print(
        "HERE IS WHY:\n"
        "  • When you first pick a door, you only have a 1/3 (33.3%) chance of picking\n"
        "    the car, and a 2/3 (66.7%) chance that the car is behind one of the two\n"
        "    doors you didn't pick.\n"
        "  • When the host opens one of those two unpicked doors to show a goat, the\n"
        "    host isn't guessing—they deliberately avoid the car.\n"
        "  • Because the host filters out a losing door, that entire 2/3 probability\n"
        "    now concentrates onto the single remaining unopened door.\n"
        "  • Staying keeps your original 1/3 odds, while switching gives you 2/3 odds!"
    )
    print("=" * 70)


def main():
    print_intro()

    # Step 1: Ask the user to guess BEFORE revealing the explanation
    while True:
        guess = input(
            "Before we reveal the math, which strategy do you think is better? (switch / stay / equal): "
        ).strip().lower()
        if guess in {"switch", "stay", "equal"}:
            break
        print("Please type 'switch', 'stay', or 'equal'.")

    # Step 2: Ask the user where to hide the car
    print("\nAvailable doors:", ", ".join(DOORS))
    while True:
        car_door = input("Which door do you want to hide the car behind? ").strip()
        if car_door in {"1", "2", "3"}:
            car_door = f"Door_{car_door}"
        else:
            car_door = car_door.capitalize()

        if car_door in DOORS:
            break
        print("Invalid choice. Please enter Door_1, Door_2, or Door_3.")

    trials = 100_000
    print(
        f"\nCar hidden behind {car_door}! Running {trials:,} simulations for each strategy...\n"
        "(In every run, the contestant picks a door randomly via random.choice, and the host\n"
        "opens a remaining goat door.)"
    )

    # Simulation 1: Always Switch
    switch_wins, switch_samples = run_simulation(car_door, strategy="switch", trials=trials)
    display_results(
        "SIMULATION 1: CONTESTANT ALWAYS SWITCHES (First 5 Samples)",
        switch_samples,
        switch_wins,
        trials,
    )

    # Simulation 2: Always Stay
    stay_wins, stay_samples = run_simulation(car_door, strategy="stay", trials=trials)
    display_results(
        "SIMULATION 2: CONTESTANT ALWAYS STAYS (First 5 Samples)",
        stay_samples,
        stay_wins,
        trials,
    )

    # Step 3: Reveal the explanation at the end
    print_explanation(guess)


if __name__ == "__main__":
    main()
