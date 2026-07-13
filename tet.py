import pygame
import random

pygame.init()
CELL = 30
COLS, ROWS = 10, 20
W, H = COLS * CELL, ROWS * CELL
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Tetris")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 40)

COLORS = [(0, 240, 240), (240, 240, 0), (160, 0, 240),
          (0, 240, 0), (240, 0, 0), (0, 0, 240), (240, 160, 0)]

SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]],
    [[0, 1, 0], [1, 1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 0], [0, 1, 1]],
    [[1, 0, 0], [1, 1, 1]],
    [[0, 0, 1], [1, 1, 1]],
]

grid = [[0]*COLS for _ in range(ROWS)]


def new_piece():
    idx = random.randrange(len(SHAPES))
    return {"shape": SHAPES[idx], "color": COLORS[idx], "x": COLS//2 - 2, "y": 0}


def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]


def valid(shape, ox, oy):
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell:
                nx, ny = ox + x, oy + y
                if nx < 0 or nx >= COLS or ny >= ROWS:
                    return False
                if ny >= 0 and grid[ny][nx]:
                    return False
    return True


def lock_piece(piece):
    for y, row in enumerate(piece["shape"]):
        for x, cell in enumerate(row):
            if cell:
                grid[piece["y"]+y][piece["x"]+x] = piece["color"]


def clear_lines():
    global grid
    new_grid = [row for row in grid if any(c == 0 for c in row)]
    cleared = ROWS - len(new_grid)
    grid = [[0]*COLS for _ in range(cleared)] + new_grid
    return cleared


piece = new_piece()
score = 0
fall_time = 0
fall_speed = 500
running = True
game_over = False

while running:
    dt = clock.tick(60)
    fall_time += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and not game_over:
            if event.key == pygame.K_LEFT and valid(piece["shape"], piece["x"]-1, piece["y"]):
                piece["x"] -= 1
            elif event.key == pygame.K_RIGHT and valid(piece["shape"], piece["x"]+1, piece["y"]):
                piece["x"] += 1
            elif event.key == pygame.K_DOWN and valid(piece["shape"], piece["x"], piece["y"]+1):
                piece["y"] += 1
            elif event.key == pygame.K_UP:
                rotated = rotate(piece["shape"])
                if valid(rotated, piece["x"], piece["y"]):
                    piece["shape"] = rotated
        if event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_r:
            grid = [[0]*COLS for _ in range(ROWS)]
            piece = new_piece()
            score = 0
            game_over = False

    if not game_over and fall_time >= fall_speed:
        fall_time = 0
        if valid(piece["shape"], piece["x"], piece["y"]+1):
            piece["y"] += 1
        else:
            lock_piece(piece)
            score += clear_lines() * 100
            piece = new_piece()
            if not valid(piece["shape"], piece["x"], piece["y"]):
                game_over = True

    screen.fill((15, 15, 20))
    for y in range(ROWS):
        for x in range(COLS):
            if grid[y][x]:
                pygame.draw.rect(
                    screen, grid[y][x], (x*CELL, y*CELL, CELL-1, CELL-1))

    if not game_over:
        for y, row in enumerate(piece["shape"]):
            for x, cell in enumerate(row):
                if cell:
                    px, py = (piece["x"]+x)*CELL, (piece["y"]+y)*CELL
                    pygame.draw.rect(
                        screen, piece["color"], (px, py, CELL-1, CELL-1))

    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))

    if game_over:
        msg = font.render("Game Over - R to restart", True, (255, 255, 255))
        screen.blit(msg, (W//2 - msg.get_width()//2, H//2))

    pygame.display.flip()

pygame.quit()
