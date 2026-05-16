"""
wordle
fran
v sept 15 2025
"""

# Imports
import pygame, math, random, string, time

# Initialize Pygame
pygame.init()
pygame.font.init()

# Set up display
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 730
CAPTION = "wordle"
FPS = 60

screen = pygame.display.set_mode([SCREEN_WIDTH, SCREEN_HEIGHT])
word_frame = screen.subsurface(pygame.Rect(SCREEN_WIDTH // 2 - 200, 10, 400, 504))
keyboard_rect = pygame.Rect(SCREEN_WIDTH // 2 - 250, 522, 500, 198)
keyboard_frame = screen.subsurface(keyboard_rect)
kb_x, kb_y = SCREEN_WIDTH // 2, 522
pygame.display.set_caption(CAPTION)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_GREY = (18, 18, 19)
LIGHT_GREY = (129, 131, 132)
GREY = (58, 58, 60)
GREEN = (83, 141, 78)
YELLOW = (181, 159, 59)

# Fonts
FONT_SM = pygame.font.Font(None, 27)
FONT_SD = pygame.font.Font(None, 40)
FONT_MD = pygame.font.Font(None, 64)
FONT_LG = pygame.font.Font(None, 96)

# Images
backspace_img = pygame.image.load('backspace.png').convert_alpha()

# Globals
running = True
word = ""
tries_left = 6
current_try = 1
current_guess = ""
guessed = []
guessing = False
game_end = False
wins = 0
msg = ""
with open("words.txt", "r") as f:
    words = f.read().splitlines()

keys = {}
for letter in list(string.ascii_uppercase):
    keys[letter] = [0, 0, LIGHT_GREY]

# Game functions
def new_word():
    global word
    word = random.choice(words)

def end_game():
    global wins, msg, game_end, guessed
    if not guessing and game_end: # precaution
        game_end = True
        if word in guessed:
            msg = f"You won with {tries_left} \n{'tries' if tries_left > 1 or tries_left == 0 else 'try'} left!"
        else:
            msg = f"You lost :(. \nThe word was {word}."
        msg = f"{msg}\nPress Enter to \ntry again :)"

def new_game():
    global tries_left, current_try, current_guess, guessed, guessing, msg, game_end, wins, keys
    # reset stats
    if word in guessed:
        wins += 1
    keys.clear()
    for lt in list(string.ascii_uppercase):
        keys[lt] = [0, 0, LIGHT_GREY]
    tries_left = 6
    current_try = 1
    current_guess = ""
    guessed = []
    msg = ""
    guessing = True
    game_end = False

    # choose new word
    new_word()

# drawing

def show_guesses():
    global keys
    box_size = 75
    padding = 5
    # fill in the current guess first
    for i, l in enumerate(current_guess):
        lt_txt = FONT_MD.render(l.upper(), True, WHITE)
        rect = lt_txt.get_rect()
        x = i * (box_size + padding) + (box_size // 2)
        y = (current_try - 1) * (box_size + padding) + (box_size // 2)
        rect.center = (x, y)
        word_frame.blit(lt_txt, rect)

    # fill in the past guesses
    for n, guess in enumerate(guessed):
        remaining = list(word)

        result = [GREY] * len(word)
        for i, l in enumerate(guess):
            if l == word[i]:
                result[i] = GREEN
                remaining[i] = None

        for i, l in enumerate(guess):
            if result[i] == GREY and l in remaining:
                result[i] = YELLOW
                remaining[remaining.index(l)] = None

        for i, l in enumerate(guess):
            bg_rgb = result[i]
            keys[l.upper()][-1] = bg_rgb

            x = i * (box_size + padding)
            y = n * (box_size + padding)
            pygame.draw.rect(word_frame, bg_rgb, (x, y, box_size, box_size))

            lt_txt = FONT_MD.render(l.upper(), True, WHITE)
            cx, cy = x + box_size // 2, y + box_size // 2
            lt_rect = lt_txt.get_rect()
            lt_rect.center = (cx, cy)
            word_frame.blit(lt_txt, lt_rect)

def show_keyboard():
    global backspace_img
    # ugly right now but it works
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    padding = 5
    total_width = keyboard_frame.get_width()
    box_size = total_width // 10 - padding
    enter, back = [0, 0], [0, 0]

    for j, row in enumerate(rows):
        row_width = len(row) * (box_size + padding) - padding
        x_offset = (total_width - row_width) // 2
        y = j * (box_size + padding)
        for i, l in enumerate(row):
            x = x_offset + i * (box_size + padding)
            enter[0] = x if (j == 0 and i == 0) else enter[0]
            enter[1] = y if (j == 2 and i == 0 ) else enter[1]
            back[0] = x + box_size + padding if (j == 2 and i == len(row) - 1) else back[0]
            back[1] = y if (j == 2) else back[1]

            bg_rgb = keys.get(l, LIGHT_GREY)[2]
            keys[l][0], keys[l][1] = x, y
            pygame.draw.rect(keyboard_frame, bg_rgb, (x, y, box_size, box_size), 0, 3)
            lt_txt = FONT_MD.render(l, True, WHITE)

            cx = x + box_size // 2
            cy = y + box_size // 2
            lt_rect = lt_txt.get_rect()
            lt_rect.center = (cx, cy)
            keyboard_frame.blit(lt_txt, lt_rect)

    pygame.draw.rect(keyboard_frame, LIGHT_GREY, (enter[0], enter[1], box_size + 25, box_size), 0, 3)
    enter_txt = FONT_SM.render("ENTER", True, WHITE)
    ecx, ecy = enter[0] + (box_size + 25) // 2, enter[1] + box_size // 2
    enter_txt_rect = enter_txt.get_rect()
    enter_txt_rect.center = (ecx, ecy)
    keyboard_frame.blit(enter_txt, enter_txt_rect)

    pygame.draw.rect(keyboard_frame, LIGHT_GREY, (back[0], back[1], box_size + 25, box_size), 0, 3)
    backspace_img = pygame.transform.scale(backspace_img, (box_size, box_size))
    keyboard_frame.blit(backspace_img, (back[0] + 10, back[1]))

def show_stats():
    for i, line in enumerate(msg.split("\n")):
        msg_txt = FONT_SD.render(line, True, WHITE)
        msg_rect = msg_txt.get_rect()
        msg_rect.topleft = (10, SCREEN_HEIGHT // 2 - 200 + i*40)
        screen.blit(msg_txt, msg_rect)

    wins_txt = FONT_SD.render(f"Wins: {wins}", True, WHITE)
    wins_rect = wins_txt.get_rect()
    wins_rect.topleft = (10, SCREEN_HEIGHT // 2 - 50 + 80)
    screen.blit(wins_txt, wins_rect)

def draw_frame():
    box_size = 75
    padding = 5
    for row in range(6):
        for col in range(5):
            x = col * (box_size + padding)
            y = row * (box_size + padding)
            pygame.draw.rect(word_frame, GREY, (x, y, box_size, box_size), 3)
    show_guesses()
    show_keyboard()

def render():
    screen.fill(DARK_GREY)
    draw_frame()
    show_stats()

def process_input():
    global running, current_try, current_guess, tries_left, guessed, msg, game_end, guessing

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and guessing and len(current_guess) == 5 and current_guess in words:
                guessed.append(current_guess)
                tries_left -= 1
                current_try += 1
                current_guess = ""
                msg = ""
            elif guessing and event.key == pygame.K_RETURN and (len(current_guess) < 5 or current_guess not in words):
                msg = "Not a word :("
            elif guessing and event.unicode.isalpha() and len(current_guess) < 5:
                current_guess += event.unicode
            elif guessing and event.key == pygame.K_BACKSPACE and current_guess:
                current_guess =  current_guess[:-1]
            elif not guessing and event.key == pygame.K_RETURN and "Press Enter" in msg:
                new_game()
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            if keyboard_rect.collidepoint(mx, my) and guessing:
                rel_x = mx - keyboard_rect.left
                rel_y = my - keyboard_rect.top
                relative_pos = (rel_x, rel_y)
                for l, (x, y, color) in keys.items():
                    size = 45
                    if x <= relative_pos[0] <= x + size and y <= relative_pos[1] <= y + size:
                        pygame.event.post(pygame.event.Event(
                            pygame.KEYDOWN, {"key": getattr(pygame, f"K_{l.lower()}"),
                                             "unicode": l.lower()}
                        ))
                        return ...
                if 2 <= relative_pos[0] <= 72 and 100 <= relative_pos[1] <= 145:
                    pygame.event.post(pygame.event.Event(
                        pygame.KEYDOWN, {"key": getattr(pygame, f"K_RETURN"),
                                        "unicode": "\r"}
                    ))
                elif 427 <= relative_pos[0] <= 497 and 100 <= relative_pos[1] <= 145:
                    pygame.event.post(pygame.event.Event(
                        pygame.KEYDOWN, {"key": getattr(pygame, f"K_BACKSPACE"),
                                        "unicode": "\b"}
                    ))

def update():
    global guessing, game_end
    if word in guessed or tries_left == 0:
        guessing = False
        game_end = True
        end_game()

def loop():
    clock = pygame.time.Clock()
    new_game()

    while running:
        process_input()
        update()
        render()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    loop()
