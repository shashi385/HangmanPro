import random

WORDS = [
    "python", "computer", "college", "programming",
    "developer", "database", "machine", "learning"
]

def play_game():
    secret_word = random.choice(WORDS)
    guessed_letters = set()
    attempts = 6

    print("\n===== WELCOME TO HANGMAN =====")

    while attempts > 0:
        display = " ".join(
            letter if letter in guessed_letters else "_"
            for letter in secret_word
        )
        print("\nWord:", display)
        print("Attempts left:", attempts)
        print("Guessed letters:", ", ".join(sorted(guessed_letters)) or "None")

        if all(letter in guessed_letters for letter in secret_word):
            print("\nCongratulations! You won!")
            return

        guess = input("Guess one letter: ").strip().lower()

        if len(guess) != 1 or not guess.isalpha():
            print("Please enter exactly one alphabet.")
            continue

        if guess in guessed_letters:
            print("You already guessed that letter.")
            continue

        guessed_letters.add(guess)

        if guess in secret_word:
            print("Correct guess!")
        else:
            attempts -= 1
            print("Wrong guess!")

    print("\nGame over!")
    print("The correct word was:", secret_word)


if __name__ == "__main__":
    while True:
        play_game()
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != "y":
            print("Thanks for playing!")
            break
