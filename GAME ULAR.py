import tkinter
import random

ROWS = 25
COLS = 25
TILE_SIZE = 25

WINDOW_WIDTH = TILE_SIZE * ROWS
WINDOW_HEIGHT = TILE_SIZE * COLS

class Tile:
    def __init__(self, x, y,):
        self.x = x
        self.y = y

#game window
window = tkinter.Tk()
window.title("Snake")
window.resizable(False, False)

canvas = tkinter.Canvas(window, bg = "white", width = WINDOW_WIDTH, height = WINDOW_HEIGHT, borderwidth = 0, highlightthickness = 0)
canvas.pack()
window.update()

#center the window
window_width = window.winfo_width()
window_height = window.winfo_height()
screen_width = window.winfo_screenwidth()
screen_height = window.winfo_screenheight()

window_x = int((screen_width/2) - (window_width/2))
window_y = int((screen_height/2) - (window_height/2))
#format "(w)x(h)+(x)+(y)"
window.geometry(f"{window_width}x{window_height}+{window_x}+{window_y}")

#initialize game
snake = Tile(5*TILE_SIZE, 5*TILE_SIZE) #single tile, snake's head
food = Tile(10*TILE_SIZE, 10*TILE_SIZE)
snake_body = [] #multiple snake tiles
velocityX = 0
velocityY = 0
game_over = False
score = 0
lives = 3
paused = False
DEATH_PAUSE = 1000
dead_flash = False
started = False


HEART_PIXEL = 5

def set_dead_flash(value):
    global dead_flash
    dead_flash = value

def change_direction(e):
    global velocityX, velocityY, game_over, started

    # PLAY AGAIN
    if game_over and e.keysym.lower() == "r":
        reset_game()
        return

    if not started:
        started = True
        velocityX = 1
        velocityY = 0
        return

    if game_over:
        return

    if e.keysym == "Up" and velocityY != 1:
        velocityX = 0
        velocityY = -1
    elif e.keysym == "Down" and velocityY != -1:
        velocityX = 0
        velocityY = 1
    elif e.keysym == "Left" and velocityX != 1:
        velocityX = -1
        velocityY = 0
    elif e.keysym == "Right" and velocityX != -1:
        velocityX = 1
        velocityY = 0

def reset_snake():
    global snake, snake_body, velocityX, velocityY
    snake.x = 5 * TILE_SIZE
    snake.y = 5 * TILE_SIZE
    snake_body.clear()
    velocityX = 0
    velocityY = 0

def reset_game():
    global score, lives, game_over, paused, started, dead_flash
    score = 0
    lives = 3
    game_over = False
    paused = False
    started = False
    dead_flash = False
    reset_snake()

def resume_after_death():
    global paused
    paused = False

def draw_heart(x, y, size):
    pixels = [(1,0), (3,0), (0,1), (1,1), (2,1), (3,1), (4,1), (0,2), (1,2), (2,2), (3,2), (4,2), (1,3), (2,3), (3,3), (2,4)]

    for px, py in pixels:
        canvas.create_rectangle(x + px*size, y + py*size, x + px*size + size, y + py*size + size, fill="red", outline="")

def draw_pixel_apple(x, y, size):
    # 1 = merah (apel), 2 = hijau (daun)
    pixels = [
        (2,0,1),(3,0,1),
        (1,1,1),(2,1,1),(3,1,1),(4,1,1),
        (0,2,1),(1,2,1),(2,2,1),(3,2,1),(4,2,1),(5,2,1),
        (0,3,1),(1,3,1),(2,3,1),(3,3,1),(4,3,1),(5,3,1),
        (1,4,1),(2,4,1),(3,4,1),(4,4,1),
        (2,5,1),(3,5,1),

        # daun
        (3,-1,2)]
    
    for px, py, color in pixels:
        fill_color = "red" if color == 1 else "green"
        canvas.create_rectangle(x + px*size, y + py*size, x + px*size + size, y + py*size + size, fill=fill_color, outline="")

def draw_pixel_snake(x, y, size, is_head=False, dead=False):
    # 1 = badan, 2 = mata
    pixels = [
        (1,0,1),(2,0,1),(3,0,1),
        (0,1,1),(1,1,1),(2,1,1),(3,1,1),(4,1,1),
        (0,2,1),(1,2,1),(2,2,1),(3,2,1),(4,2,1),
        (0,3,1),(1,3,1),(2,3,1),(3,3,1),(4,3,1),
        (1,4,1),(2,4,1),(3,4,1)]

    # mata untuk kepala
    eyes = [(1,1,2),(3,1,2)] if is_head else []

    for px, py, color in pixels + eyes:
        fill = "black" if color == 2 else ("red" if dead else "lime green")
        canvas.create_rectangle(x + px*size, y + py*size, x + px*size + size, y + py*size + size, fill=fill, outline="")

def draw_pixel_grass(x, y, size):
    pixels = [
        (1,0),(3,0),
        (0,1),(2,1),(4,1),
        (1,2),(3,2)]

    for px, py in pixels:
        canvas.create_rectangle(x + px*size, y + py*size, x + px*size + size, y + py*size + size, fill="#5aa93c", outline="")

def draw_grass_background():
    for row in range(ROWS):
        for col in range(COLS):
            x = col * TILE_SIZE
            y = row * TILE_SIZE
            draw_pixel_grass(x + 4, y + 4, 3)

def move():
    global snake, food, snake_body, game_over, score, lives, paused, dead_flash

    if not started:
        return


    if game_over or paused:
        return

    # nabrak tembok
    if snake.x < 0 or snake.x >= WINDOW_WIDTH or snake.y < 0 or snake.y >= WINDOW_HEIGHT:
        lives -= 1
        dead_flash = True
        paused = True
        window.after(500, lambda: set_dead_flash(False))

        if lives <= 0:
            game_over = True
        else:
            window.after(500, reset_snake)
            window.after(DEATH_PAUSE, resume_after_death)
        return

    # makanan
    if snake.x == food.x and snake.y == food.y:
        if snake_body:
            last = snake_body[-1]
            snake_body.append(Tile(last.x, last.y))
        else:
            snake_body.append(Tile(snake.x, snake.y))

        food.x = random.randint(0, COLS - 1) * TILE_SIZE
        food.y = random.randint(0, ROWS - 1) * TILE_SIZE
        score += 1

    # update badan
    for i in range(len(snake_body) - 1, -1, -1):
        if i == 0:
            snake_body[i].x = snake.x
            snake_body[i].y = snake.y
        else:
            snake_body[i].x = snake_body[i - 1].x
            snake_body[i].y = snake_body[i - 1].y

    # gerak kepala
    snake.x += velocityX * TILE_SIZE
    snake.y += velocityY * TILE_SIZE

    # nabrak badan
    for tile in snake_body:
        if snake.x == tile.x and snake.y == tile.y:
            lives -= 1
            dead_flash = True
            paused = True
            window.after(500, lambda: set_dead_flash(False))

            if lives <= 0:
                window.after(500, lambda: setattr(globals(), 'game_over', True))
            else:
                window.after(500, reset_snake)
                window.after(DEATH_PAUSE, resume_after_death)
            return
def draw():
    global snake, food, snake_body, game_over, score, lives

    canvas.delete("all")
    canvas.create_text(
    WINDOW_WIDTH / 2,
    20,
    text="GAME BY MUHAMMAD GHIFAAR", font="Courier 12", fill="black")

    draw_grass_background()

    # START SCREEN
    if not started:
        canvas.create_text(
            WINDOW_WIDTH/2,
            WINDOW_HEIGHT/2,
            font="Courier 18",
            text="PRESS ANY KEY TO START",
            fill="black")
        
        window.after(100, draw)
        return

    move()

    # GAME DRAW
    draw_pixel_snake(snake.x + 2, snake.y + 2, 4, is_head=True, dead=dead_flash)
    draw_pixel_apple(food.x + 3, food.y + 3, 4)

    for tile in snake_body:
        draw_pixel_snake(tile.x + 2, tile.y + 2, 4, dead=dead_flash)

    if game_over:
       canvas.create_text(
        WINDOW_WIDTH/2,
        WINDOW_HEIGHT/2 - 20,
        font="Courier 20",
        text="GAME OVER",
        fill="black")

       canvas.create_text(
        WINDOW_WIDTH/2,
        WINDOW_HEIGHT/2 + 10,
        font="Courier 14",
        text=f"Score: {score}",
        fill="black")

       canvas.create_text(
        WINDOW_WIDTH/2,
        WINDOW_HEIGHT/2 + 40,
        font="Courier 12",
        text="Press R to Play Again",
        fill="black")

    elif paused:
        canvas.create_text(WINDOW_WIDTH/2, WINDOW_HEIGHT/2,
                           font="Courier 20", text="You Died!", fill="black")

    else:
        canvas.create_text(50, 20, font="Courier 10",
                           text=f"Score: {score}", fill="black")

        heart_spacing = 35
        start_x = WINDOW_WIDTH - (lives * heart_spacing) - 20
        for i in range(lives):
            draw_heart(start_x + i * heart_spacing, 10, HEART_PIXEL)

    window.after(100, draw) #100ms = 1/10 second, 10 frames/second

draw()

window.bind("<KeyPress>", change_direction)
window.mainloop()