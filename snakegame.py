import pygame
import random
import sys
 
# ── Constants ──────────────────────────────────────────────────────────────────
CELL        = 24
COLS        = 25
ROWS        = 22
HUD         = 50
WIN_W       = COLS * CELL
WIN_H       = ROWS * CELL + HUD
 
INITIAL_FPS = 8
MAX_FPS     = 22
 
# ── Palette ────────────────────────────────────────────────────────────────────
BG          = (15,  15,  20)
GRID_LINE   = (25,  25,  35)
HEAD_COL    = (80,  220, 100)
BODY_COL    = (40,  160,  70)
APPLE_COL   = (230,  60,  60)
APPLE_SHINE = (255, 140, 140)
TEXT_COL    = (220, 220, 220)
DIM_COL     = (120, 120, 130)
OVERLAY_BG  = (10,  10,  15, 200)
PAUSE_COL   = (255, 200,  60)
GAMEOVER_C  = (230,  60,  60)
BORDER_COL  = (60,   60,  80)
 
UP    = ( 0, -1)
DOWN  = ( 0,  1)
LEFT  = (-1,  0)
RIGHT = ( 1,  0)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}
 
 
class Snake:
    def __init__(self):
        cx, cy = COLS // 2, ROWS // 2
        self.body      = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = RIGHT
        self._next_dir = RIGHT
        self.grew      = False
 
    @property
    def head(self):
        return self.body[0]
 
    def queue_turn(self, d):
        if d != OPPOSITE[self.direction]:
            self._next_dir = d
 
    def move(self):
        self.direction = self._next_dir
        hx, hy = self.head
        dx, dy = self.direction
        self.body.insert(0, (hx + dx, hy + dy))
        if not self.grew:
            self.body.pop()
        self.grew = False
 
    def grow(self):
        self.grew = True
 
    def is_dead(self):
        hx, hy = self.head
        if not (0 <= hx < COLS and 0 <= hy < ROWS):
            return True
        return self.head in self.body[1:]
 
 
def random_apple(occupied):
    free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in occupied]
    return random.choice(free) if free else None
 
 
def cell_rect(x, y):
    return pygame.Rect(x * CELL, HUD + y * CELL, CELL, CELL)
 
 
def draw_grid(surf):
    for x in range(COLS + 1):
        pygame.draw.line(surf, GRID_LINE, (x * CELL, HUD), (x * CELL, WIN_H))
    for y in range(ROWS + 1):
        pygame.draw.line(surf, GRID_LINE, (0, HUD + y * CELL), (WIN_W, HUD + y * CELL))
    pygame.draw.rect(surf, BORDER_COL, (0, HUD, WIN_W, ROWS * CELL), 2)
 
 
def draw_snake(surf, snake):
    for i, (x, y) in enumerate(snake.body):
        r = cell_rect(x, y).inflate(-4, -4)
        pygame.draw.rect(surf, HEAD_COL if i == 0 else BODY_COL, r, border_radius=6)
        if i == 0:
            dx, dy = snake.direction
            ex = r.centerx + dx * 5 - dy * 4
            ey = r.centery + dy * 5 - dx * 4
            pygame.draw.circle(surf, (15, 15, 20), (ex, ey), 3)
            pygame.draw.circle(surf, (15, 15, 20), (ex + dy * 8, ey + dx * 8), 3)
 
 
def draw_apple(surf, apple):
    if not apple:
        return
    r = cell_rect(*apple).inflate(-6, -6)
    pygame.draw.ellipse(surf, APPLE_COL, r)
    pygame.draw.ellipse(surf, APPLE_SHINE, pygame.Rect(r.x + 4, r.y + 4, r.width // 3, r.height // 3))
 
 
def draw_hud(surf, font, score, high_score):
    surf.fill((20, 20, 28), (0, 0, WIN_W, HUD))
    pygame.draw.line(surf, BORDER_COL, (0, HUD - 1), (WIN_W, HUD - 1), 1)
    def blit(text, color, cx):
        t = font.render(text, True, color)
        surf.blit(t, (cx, HUD // 2 - t.get_height() // 2))
    blit(f"SCORE  {score}",        TEXT_COL, 14)
    t = font.render(f"BEST  {high_score}", True, DIM_COL)
    surf.blit(t, (WIN_W // 2 - t.get_width() // 2, HUD // 2 - t.get_height() // 2))
    t2 = font.render("P pause   Q quit", True, DIM_COL)
    surf.blit(t2, (WIN_W - t2.get_width() - 14, HUD // 2 - t2.get_height() // 2))
 
 
def draw_overlay(surf, big_font, small_font, lines, color):
    ov = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
    ov.fill(OVERLAY_BG)
    surf.blit(ov, (0, 0))
    cy = WIN_H // 2 - len(lines) * 24
    for text, big in lines:
        f = big_font if big else small_font
        c = color if big else DIM_COL
        rendered = f.render(text, True, c)
        surf.blit(rendered, (WIN_W // 2 - rendered.get_width() // 2, cy))
        cy += rendered.get_height() + 10
 
 
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Snake")
    big_font   = pygame.font.SysFont("consolas,monospace", 36, bold=True)
    small_font = pygame.font.SysFont("consolas,monospace", 18)
    clock      = pygame.time.Clock()
    high_score = 0
 
    while True:
        snake     = Snake()
        apple     = random_apple(set(snake.body))
        score     = 0
        fps       = INITIAL_FPS
        paused    = False
        game_over = False
 
        while True:
            restart = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_q, pygame.K_ESCAPE):
                        pygame.quit(); sys.exit()
                    if event.key == pygame.K_p and not game_over:
                        paused = not paused
                    if game_over and event.key == pygame.K_r:
                        restart = True
                    if not paused and not game_over:
                        if event.key in (pygame.K_UP,    pygame.K_w): snake.queue_turn(UP)
                        if event.key in (pygame.K_DOWN,  pygame.K_s): snake.queue_turn(DOWN)
                        if event.key in (pygame.K_LEFT,  pygame.K_a): snake.queue_turn(LEFT)
                        if event.key in (pygame.K_RIGHT, pygame.K_d): snake.queue_turn(RIGHT)
 
            if restart:
                break
 
            if not paused and not game_over:
                snake.move()
                if snake.is_dead():
                    game_over = True
                    high_score = max(high_score, score)
                elif snake.head == apple:
                    snake.grow()
                    score += 10
                    high_score = max(high_score, score)
                    fps = min(MAX_FPS, fps + 0.4)
                    apple = random_apple(set(snake.body))
 
            screen.fill(BG)
            draw_grid(screen)
            draw_apple(screen, apple)
            draw_snake(screen, snake)
            draw_hud(screen, small_font, score, high_score)
 
            if paused:
                draw_overlay(screen, big_font, small_font,
                    [("PAUSED", True), ("Press P to resume", False)], PAUSE_COL)
            if game_over:
                draw_overlay(screen, big_font, small_font, [
                    ("GAME OVER", True),
                    (f"Score: {score}", False),
                    ("", False),
                    ("R  to play again", False),
                    ("Q  to quit", False),
                ], GAMEOVER_C)
 
            pygame.display.flip()
            clock.tick(fps if not paused and not game_over else 30)
 
 
if __name__ == "__main__":
    main()
 