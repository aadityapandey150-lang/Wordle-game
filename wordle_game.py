import tkinter as tk
import random
from collections import Counter

# ============================================================
# LOAD WORD DATABASE
# ============================================================

try:
    with open("wordlewords.txt", "r") as file:
        valid_words = {
            word.strip().upper()
            for word in file
            if len(word.strip()) == 5
            and word.strip().isalpha()
        }

except FileNotFoundError:
    print("ERROR: wordlewords.txt not found!")
    print("Put wordlewords.txt in the same folder as this Python file.")
    exit()


if not valid_words:
    print("ERROR: wordlewords.txt is empty!")
    exit()


# ============================================================
# GAME VARIABLES
# ============================================================

current_row = 0
current_col = 0
game_over = False

secret_word = random.choice(list(valid_words))

# Store keyboard buttons
keyboard_buttons = {}


# ============================================================
# MAIN WINDOW
# ============================================================

root = tk.Tk()

root.title("Python Wordle")
root.geometry("500x800")
root.resizable(False, False)
root.configure(bg="#121213")


# ============================================================
# TITLE
# ============================================================

title = tk.Label(
    root,
    text="WORDLE",
    font=("Arial", 32, "bold"),
    fg="white",
    bg="#121213"
)

title.pack(pady=20)


# ============================================================
# MESSAGE
# ============================================================

message = tk.Label(
    root,
    text="",
    font=("Arial", 14, "bold"),
    fg="white",
    bg="#121213"
)

message.pack(pady=5)


# ============================================================
# GAME BOARD
# ============================================================

board = tk.Frame(
    root,
    bg="#121213"
)

board.pack(pady=10)

tiles = []

for row in range(6):

    row_tiles = []

    for col in range(5):

        tile = tk.Label(
            board,
            text="",
            width=3,
            height=1,
            font=("Arial", 24, "bold"),
            fg="white",
            bg="#121213",
            relief="solid",
            borderwidth=2
        )

        tile.grid(
            row=row,
            column=col,
            padx=4,
            pady=4
        )

        row_tiles.append(tile)

    tiles.append(row_tiles)


# ============================================================
# CHECK WORD
# ============================================================

def check_word(guess):

    """
    Wordle logic:

    GREEN  = correct letter + correct position
    YELLOW = correct letter + wrong position
    GRAY   = letter doesn't exist / already used
    """

    result = ["gray"] * 5

    # Count letters in secret word
    remaining = Counter(secret_word)

    # --------------------------------------------------------
    # FIRST PASS - GREEN
    # --------------------------------------------------------

    for i in range(5):

        if guess[i] == secret_word[i]:

            result[i] = "green"

            remaining[guess[i]] -= 1


    # --------------------------------------------------------
    # SECOND PASS - YELLOW
    # --------------------------------------------------------

    for i in range(5):

        if result[i] == "green":
            continue

        letter = guess[i]

        if remaining[letter] > 0:

            result[i] = "yellow"

            remaining[letter] -= 1


    # --------------------------------------------------------
    # APPLY COLORS TO BOARD
    # --------------------------------------------------------

    for i in range(5):

        if result[i] == "green":

            tiles[current_row][i].config(
                bg="#538D4E",
                fg="white"
            )

        elif result[i] == "yellow":

            tiles[current_row][i].config(
                bg="#B59F3B",
                fg="white"
            )

        else:

            tiles[current_row][i].config(
                bg="#3A3A3C",
                fg="white"
            )


    return result


# ============================================================
# UPDATE KEYBOARD COLORS
# ============================================================

def update_keyboard(guess, result):

    """
    Updates the on-screen keyboard.

    Green has highest priority.
    Yellow has second priority.
    Gray has lowest priority.
    """

    priority = {
        "gray": 1,
        "yellow": 2,
        "green": 3
    }

    for letter, color in zip(guess, result):

        button = keyboard_buttons.get(letter)

        if button is None:
            continue

        current_color = getattr(button, "wordle_state", "gray")

        if priority[color] > priority[current_color]:

            button.config(
                bg={
                    "green": "#538D4E",
                    "yellow": "#B59F3B",
                    "gray": "#3A3A3C"
                }[color]
            )

            button.wordle_state = color


# ============================================================
# SUBMIT GUESS
# ============================================================

def submit_guess():

    global current_row
    global current_col
    global game_over

    if game_over:
        return

    # --------------------------------------------------------
    # CHECK 5 LETTERS
    # --------------------------------------------------------

    if current_col != 5:

        message.config(
            text="Enter a 5-letter word!"
        )

        return


    # --------------------------------------------------------
    # GET GUESS
    # --------------------------------------------------------

    guess = ""

    for col in range(5):
        guess += tiles[current_row][col]["text"]


    # --------------------------------------------------------
    # VALID WORD CHECK
    # --------------------------------------------------------

    if guess not in valid_words:

        message.config(
            text="Not a valid word!"
        )

        return


    # --------------------------------------------------------
    # CHECK WORD
    # --------------------------------------------------------

    result = check_word(guess)

    update_keyboard(
        guess,
        result
    )


    # --------------------------------------------------------
    # WIN
    # --------------------------------------------------------

    if guess == secret_word:

        message.config(
            text="YOU WIN!"
        )

        game_over = True

        return


    # --------------------------------------------------------
    # MOVE TO NEXT ROW
    # --------------------------------------------------------

    current_row += 1
    current_col = 0


    # --------------------------------------------------------
    # GAME OVER
    # --------------------------------------------------------

    if current_row >= 6:

        message.config(
            text=f"Game Over! Word: {secret_word}"
        )

        game_over = True


# ============================================================
# DELETE LETTER
# ============================================================

def delete_letter():

    global current_col

    if game_over:
        return

    if current_col > 0:

        current_col -= 1

        tiles[current_row][current_col].config(
            text=""
        )


# ============================================================
# KEYBOARD INPUT
# ============================================================

def key_pressed(event):

    global current_col

    if game_over:
        return

    key = event.keysym.upper()


    # --------------------------------------------------------
    # LETTER
    # --------------------------------------------------------

    if len(key) == 1 and key.isalpha():

        if current_col < 5:

            tiles[current_row][current_col].config(
                text=key
            )

            current_col += 1


    # --------------------------------------------------------
    # BACKSPACE
    # --------------------------------------------------------

    elif key == "BACKSPACE":

        delete_letter()


    # --------------------------------------------------------
    # ENTER
    # --------------------------------------------------------

    elif key == "RETURN":

        submit_guess()


# ============================================================
# ON-SCREEN KEYBOARD
# ============================================================

keyboard = tk.Frame(
    root,
    bg="#121213"
)

keyboard.pack(pady=25)


keyboard_rows = [
    "QWERTYUIOP",
    "ASDFGHJKL",
    "ZXCVBNM"
]


def keyboard_click(letter):

    global current_col

    if game_over:
        return

    if current_col < 5:

        tiles[current_row][current_col].config(
            text=letter
        )

        current_col += 1


# ------------------------------------------------------------
# CREATE LETTER BUTTONS
# ------------------------------------------------------------

for row_letters in keyboard_rows:

    row_frame = tk.Frame(
        keyboard,
        bg="#121213"
    )

    row_frame.pack()

    for letter in row_letters:

        button = tk.Button(
            row_frame,
            text=letter,
            width=4,
            height=2,
            font=("Arial", 11, "bold"),
            bg="#818384",
            fg="white",
            activebackground="#818384",
            activeforeground="white",
            relief="flat",
            command=lambda l=letter: keyboard_click(l)
        )

        button.pack(
            side="left",
            padx=2,
            pady=2
        )

        button.wordle_state = "gray"

        keyboard_buttons[letter] = button


# ============================================================
# ENTER + BACKSPACE
# ============================================================

control_frame = tk.Frame(
    keyboard,
    bg="#121213"
)

control_frame.pack(pady=5)


enter_button = tk.Button(
    control_frame,
    text="ENTER",
    width=8,
    height=2,
    font=("Arial", 10, "bold"),
    bg="#818384",
    fg="white",
    relief="flat",
    command=submit_guess
)

enter_button.pack(
    side="left",
    padx=3
)


delete_button = tk.Button(
    control_frame,
    text="⌫",
    width=5,
    height=2,
    font=("Arial", 14, "bold"),
    bg="#818384",
    fg="white",
    relief="flat",
    command=delete_letter
)

delete_button.pack(
    side="left",
    padx=3
)


# ============================================================
# NEW GAME
# ============================================================

def new_game():

    global current_row
    global current_col
    global game_over
    global secret_word

    current_row = 0
    current_col = 0
    game_over = False

    secret_word = random.choice(list(valid_words))

    message.config(
        text=""
    )


    # --------------------------------------------------------
    # CLEAR BOARD
    # --------------------------------------------------------

    for row in range(6):

        for col in range(5):

            tiles[row][col].config(
                text="",
                bg="#121213",
                fg="white"
            )


    # --------------------------------------------------------
    # RESET KEYBOARD
    # --------------------------------------------------------

    for button in keyboard_buttons.values():

        button.config(
            bg="#818384"
        )

        button.wordle_state = "gray"


# ============================================================
# NEW GAME BUTTON
# ============================================================

new_game_button = tk.Button(
    root,
    text="NEW GAME",
    width=12,
    height=2,
    font=("Arial", 11, "bold"),
    bg="#538D4E",
    fg="white",
    activebackground="#538D4E",
    activeforeground="white",
    relief="flat",
    command=new_game
)

new_game_button.pack(
    pady=10
)


# ============================================================
# KEYBOARD EVENTS
# ============================================================

root.bind(
    "<Key>",
    key_pressed
)


# ============================================================
# START GAME
# ============================================================

root.mainloop()