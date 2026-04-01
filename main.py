import sys
import glob
from pathlib import Path

from src.simulate import simulate_alpha, simulate_all
from src.submit import submit_alpha
from src.results import print_results


# ── Helpers ────────────────────────────────────────────────────────────────────

def discover_alphas() -> dict[str, str]:
    """
    Walk alphas/ and return a mapping of { alpha_id: filepath }
    e.g. { "data_01": "alphas/data/data_01.py", ... }
    """
    alpha_map: dict[str, str] = {}
    for path in sorted(glob.glob("alphas/**/*.py", recursive=True)):
        alpha_id = Path(path).stem
        alpha_map[alpha_id] = path
    return alpha_map


def print_header():
    print("\n" + "═" * 50)
    print("   WQ Alpha Project — Terminal CLI")
    print("═" * 50)


def print_menu():
    print("\n  [1]  Simulate a single alpha")
    print("  [2]  Simulate all alphas")
    print("  [3]  Submit a single alpha")
    print("  [4]  View results")
    print("  [5]  List all alphas")
    print("  [0]  Exit")
    print()


def pick_alpha(alpha_map: dict[str, str]) -> tuple[str, str] | None:
    """Prompt the user to pick an alpha by number."""
    ids = list(alpha_map.keys())
    print()
    for i, alpha_id in enumerate(ids, 1):
        print(f"  [{i}]  {alpha_id}  ({alpha_map[alpha_id]})")
    print()
    choice = input("  Select alpha: ").strip()
    if not choice.isdigit() or not (1 <= int(choice) <= len(ids)):
        print("  [!] Invalid selection.")
        return None
    selected = ids[int(choice) - 1]
    return selected, alpha_map[selected]


def list_alphas(alpha_map: dict[str, str]):
    print()
    if not alpha_map:
        print("  No alphas found in alphas/ directory.")
        return
    print(f"  {'ID':<15} {'Path'}")
    print("  " + "─" * 45)
    for alpha_id, path in alpha_map.items():
        print(f"  {alpha_id:<15} {path}")


# ── Main loop ──────────────────────────────────────────────────────────────────

def main():
    print_header()
    alpha_map = discover_alphas()

    if not alpha_map:
        print("\n  [!] No alphas found in alphas/. Exiting.")
        sys.exit(1)

    while True:
        print_menu()
        choice = input("  Select option: ").strip()

        if choice == "1":
            print("\n── Simulate Single Alpha ──")
            result = pick_alpha(alpha_map)
            if result:
                alpha_id, alpha_path = result
                simulate_alpha(alpha_id, alpha_path)

        elif choice == "2":
            print("\n── Simulate All Alphas ──")
            confirm = input(f"  Simulate {len(alpha_map)} alphas? (y/n): ").strip().lower()
            if confirm == "y":
                simulate_all(alpha_map)
            else:
                print("  Cancelled.")

        elif choice == "3":
            print("\n── Submit Single Alpha ──")
            result = pick_alpha(alpha_map)
            if result:
                alpha_id, alpha_path = result
                submit_alpha(alpha_id, alpha_path)

        elif choice == "4":
            print("\n── Results ──")
            print_results()

        elif choice == "5":
            print("\n── All Alphas ──")
            list_alphas(alpha_map)

        elif choice == "0":
            print("\n  Goodbye.\n")
            sys.exit(0)

        else:
            print("  [!] Invalid option. Try again.")


if __name__ == "__main__":
    main()