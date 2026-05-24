#!/usr/bin/env python3
import random
import time
import sys
import os
import threading

WORDS = {
    "easy": [
        "cat", "dog", "sun", "hat", "run", "big", "fly", "cup", "map", "key",
        "ice", "egg", "arm", "bus", "fog", "gem", "jar", "log", "mud", "net",
    ],
    "medium": [
        "plant", "cloud", "stone", "brave", "flash", "crisp", "globe", "twist",
        "bench", "draft", "frost", "glide", "plumb", "quest", "shelf", "tramp",
        "blaze", "churn", "dwarf", "flint", "graze", "hoist", "knack", "lunch",
    ],
    "hard": [
        "python", "galaxy", "jigsaw", "quartz", "sphinx", "cactus", "frosty",
        "gravel", "humble", "jockey", "kitten", "locket", "mystic", "noodle",
        "oyster", "pillar", "quiver", "riddle", "sprout", "tangle", "unveil",
        "walnut", "xyster", "yellow", "zipper", "blazer", "clumsy", "dagger",
    ],
}

TIME_LIMITS = {"easy": 15, "medium": 12, "hard": 9}
POINTS = {"easy": 1, "medium": 2, "hard": 3}

ANSI = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "red": "\033[91m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "cyan": "\033[96m",
    "magenta": "\033[95m",
    "dim": "\033[2m",
}

def c(text, *styles):
    return "".join(ANSI[s] for s in styles) + text + ANSI["reset"]

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def scramble(word):
    letters = list(word)
    while True:
        random.shuffle(letters)
        candidate = "".join(letters)
        if candidate != word:
            return candidate

def banner():
    print(c("╔══════════════════════════════════╗", "cyan", "bold"))
    print(c("║      W O R D  S C R A M B L E   ║", "cyan", "bold"))
    print(c("╚══════════════════════════════════╝", "cyan", "bold"))
    print()

def pick_difficulty():
    print(c("Choose difficulty:", "bold"))
    print(f"  {c('1', 'yellow')} Easy   — 3-letter words, {TIME_LIMITS['easy']}s each  (+{POINTS['easy']} pt)")
    print(f"  {c('2', 'yellow')} Medium — 5-letter words, {TIME_LIMITS['medium']}s each  (+{POINTS['medium']} pts)")
    print(f"  {c('3', 'yellow')} Hard   — 6-letter words, {TIME_LIMITS['hard']}s each  (+{POINTS['hard']} pts)")
    print()
    while True:
        choice = input(c("→ ", "dim")).strip()
        if choice == "1":
            return "easy"
        elif choice == "2":
            return "medium"
        elif choice == "3":
            return "hard"
        print(c("Enter 1, 2, or 3.", "red"))

class TimedInput:
    """Gets input with a live countdown shown on the same line."""

    def __init__(self, timeout):
        self.timeout = timeout
        self.answer = None
        self.timed_out = False
        self._thread = None

    def _reader(self):
        try:
            self.answer = sys.stdin.readline().rstrip("\n")
        except EOFError:
            self.answer = ""

    def get(self, prompt):
        sys.stdout.write(prompt)
        sys.stdout.flush()

        self._thread = threading.Thread(target=self._reader, daemon=True)
        self._thread.start()

        start = time.time()
        while self._thread.is_alive():
            elapsed = time.time() - start
            remaining = self.timeout - elapsed
            if remaining <= 0:
                self.timed_out = True
                print()  # newline after timeout
                return None
            # Overwrite the timer portion right after the prompt
            countdown = f" [{remaining:4.1f}s]"
            sys.stdout.write(f"\r{prompt}{countdown}")
            sys.stdout.flush()
            time.sleep(0.1)

        sys.stdout.write("\r" + " " * 60 + "\r")  # clear timer line
        return self.answer


def play_round(word, difficulty, round_num, score, total_rounds):
    scrambled = scramble(word)
    time_limit = TIME_LIMITS[difficulty]

    print()
    print(c(f"  Round {round_num}/{total_rounds}  |  Score: {score}", "dim"))
    print()
    print(c(f"  Unscramble:  ", "bold") + c(scrambled.upper(), "magenta", "bold"))
    print()

    ti = TimedInput(time_limit)
    prompt = c("  Your answer: ", "bold")
    guess = ti.get(prompt)

    if ti.timed_out:
        print(c(f"\n  ✗ Time's up! The word was ", "red") + c(word.upper(), "bold"))
        return 0, True

    if guess is None or guess.strip() == "":
        print(c(f"\n  ✗ No answer! The word was ", "red") + c(word.upper(), "bold"))
        return 0, False

    if guess.strip().lower() == word:
        pts = POINTS[difficulty]
        print(c(f"\n  ✓ Correct! +{pts} point{'s' if pts > 1 else ''}", "green", "bold"))
        return pts, False
    else:
        print(c(f"\n  ✗ Wrong! The word was ", "red") + c(word.upper(), "bold"))
        return 0, False


def run_game():
    clear()
    banner()
    difficulty = pick_difficulty()

    rounds = 7
    word_pool = WORDS[difficulty].copy()
    random.shuffle(word_pool)
    chosen_words = word_pool[:rounds]

    score = 0
    clear()
    banner()
    print(c(f"  Difficulty: {difficulty.upper()}  |  {rounds} rounds  |  Go!\n", "yellow"))
    time.sleep(1)

    for i, word in enumerate(chosen_words, 1):
        pts, timed_out = play_round(word, difficulty, i, score, rounds)
        score += pts
        time.sleep(1.5)
        if i < rounds:
            clear()
            banner()
            print(c(f"  Difficulty: {difficulty.upper()}  |  Score so far: {score}\n", "yellow"))

    # Final screen
    clear()
    banner()
    max_score = rounds * POINTS[difficulty]
    pct = score / max_score * 100

    print(c("  ─── GAME OVER ───\n", "bold"))
    print(f"  Final score: {c(str(score), 'cyan', 'bold')} / {max_score}  ({pct:.0f}%)")
    print()

    if pct == 100:
        print(c("  Perfect score! You're a word wizard. 🧙", "green", "bold"))
    elif pct >= 70:
        print(c("  Nice work! Sharp mind.", "green"))
    elif pct >= 40:
        print(c("  Not bad — keep practicing!", "yellow"))
    else:
        print(c("  Better luck next time!", "red"))

    print()
    again = input(c("  Play again? (y/n): ", "bold")).strip().lower()
    if again == "y":
        run_game()
    else:
        print(c("\n  Thanks for playing!\n", "cyan"))


if __name__ == "__main__":
    try:
        run_game()
    except KeyboardInterrupt:
        print(c("\n\n  Quit. See you next time!\n", "dim"))
