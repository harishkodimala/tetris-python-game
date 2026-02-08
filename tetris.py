import pygame
import random

# -------------------- CONSTANTS --------------------
GRID_SIZE = 30
COLS, ROWS = 10, 20
WIDTH, HEIGHT = COLS * GRID_SIZE, ROWS * GRID_SIZE

# Tetris shapes (2D matrices)
SHAPES = [
    [[1, 1, 1], [0, 1, 0]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 0], [0, 1, 1]],
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]]
]

# Colors for blocks
COLORS = [
    (255, 0, 0),     # Red
    (0, 255, 0),     # Green
    (0, 0, 255),     # Blue
    (255, 255, 0),   # Yellow
    (255, 165, 0)    # Orange
]

# -------------------- TETRIS CLASS --------------------
class Tetris:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Tetris Game")
        self.clock = pygame.time.Clock()

        self.board = [[0] * COLS for _ in range(ROWS)]
        self.current_piece = self.new_piece()

        self.score = 0
        self.speed = 500  # milliseconds
        self.running = True
        self.last_drop_time = pygame.time.get_ticks()

    # -------------------- GAME LOGIC --------------------
    def new_piece(self):
        shape = random.choice(SHAPES)
        color = random.choice(COLORS)
        return {
            "shape": shape,
            "color": color,
            "x": COLS // 2 - len(shape[0]) // 2,
            "y": 0
        }

    def valid_position(self, offset_x=0, offset_y=0):
        for y, row in enumerate(self.current_piece["shape"]):
            for x, cell in enumerate(row):
                if cell:
                    new_x = self.current_piece["x"] + x + offset_x
                    new_y = self.current_piece["y"] + y + offset_y

                    if new_x < 0 or new_x >= COLS or new_y >= ROWS:
                        return False
                    if new_y >= 0 and self.board[new_y][new_x]:
                        return False
        return True

    def move_piece(self, dx):
        if self.valid_position(offset_x=dx):
            self.current_piece["x"] += dx

    def rotate_piece(self):
        rotated = list(zip(*self.current_piece["shape"][::-1]))
        old_shape = self.current_piece["shape"]
        self.current_piece["shape"] = rotated

        if not self.valid_position():
            self.current_piece["shape"] = old_shape

    def drop_piece(self):
        if self.valid_position(offset_y=1):
            self.current_piece["y"] += 1
        else:
            self.lock_piece()

    def lock_piece(self):
        for y, row in enumerate(self.current_piece["shape"]):
            for x, cell in enumerate(row):
                if cell:
                    self.board[self.current_piece["y"] + y][
                        self.current_piece["x"] + x
                    ] = self.current_piece["color"]

        self.clear_lines()
        self.current_piece = self.new_piece()

        if not self.valid_position():
            self.running = False  # Game Over

    def clear_lines(self):
        new_board = [row for row in self.board if any(cell == 0 for cell in row)]
        lines_cleared = ROWS - len(new_board)

        self.score += lines_cleared * 100
        self.speed = max(50, self.speed - lines_cleared * 10)

        while len(new_board) < ROWS:
            new_board.insert(0, [0] * COLS)

        self.board = new_board

    # -------------------- DRAWING --------------------
    def draw_grid(self):
        for y in range(ROWS):
            for x in range(COLS):
                color = (50, 50, 50) if self.board[y][x] == 0 else self.board[y][x]
                pygame.draw.rect(
                    self.screen,
                    color,
                    (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                )
                pygame.draw.rect(
                    self.screen,
                    (0, 0, 0),
                    (x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE),
                    1
                )

    def draw_piece(self):
        for y, row in enumerate(self.current_piece["shape"]):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(
                        self.screen,
                        self.current_piece["color"],
                        (
                            (self.current_piece["x"] + x) * GRID_SIZE,
                            (self.current_piece["y"] + y) * GRID_SIZE,
                            GRID_SIZE,
                            GRID_SIZE
                        )
                    )

    # -------------------- MAIN LOOP --------------------
    def run(self):
        font = pygame.font.Font(None, 36)

        while self.running:
            self.screen.fill((0, 0, 0))
            self.draw_grid()
            self.draw_piece()

            score_text = font.render(f"Score: {self.score}", True, (255, 255, 255))
            self.screen.blit(score_text, (10, 10))

            pygame.display.flip()

            current_time = pygame.time.get_ticks()
            if current_time - self.last_drop_time > self.speed:
                self.drop_piece()
                self.last_drop_time = current_time

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.move_piece(-1)
                    elif event.key == pygame.K_RIGHT:
                        self.move_piece(1)
                    elif event.key == pygame.K_DOWN:
                        self.drop_piece()
                    elif event.key == pygame.K_UP:
                        self.rotate_piece()

            self.clock.tick(30)

        pygame.quit()


# -------------------- RUN GAME --------------------
if __name__ == "__main__":
    game = Tetris()
    game.run()
