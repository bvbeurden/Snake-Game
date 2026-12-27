import random
import pygame
import os
import pickle
from pathlib import Path

pygame.init()

CELL_SIZE = 10
COLS = 30
ROWS = 30
BOARD_X = 30
BOARD_Y = 30
PANEL_WIDTH = 170
WIDTH = BOARD_X * 2 + COLS * CELL_SIZE + PANEL_WIDTH
HEIGHT = BOARD_Y * 2 + ROWS * CELL_SIZE
FPS = 50
font = pygame.font.Font(None, 30)
small_font = pygame.font.Font(None, 23)

BLACK = (18, 18, 24)
WHITE = (235, 235, 240)
GREEN = (0, 255, 0)
DARKGREEN = (0, 200, 0)
RED = (255, 0, 0)

HISCORE_SAVE_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), "scores")
HISCORE_SAVE_FILE = os.path.join(HISCORE_SAVE_PATH, "hiscores.dat")

class Level:
	def __init__(self, level_nr=1, starting_score=0):
		self.game_over = False
		self.level_complete = False
		self.level_nr = level_nr
		self.starting_score = starting_score
		self.score = starting_score
		self.required_score = self.set_required_score()
		self.snake = Snake()
		self.obstacles = self.create_map()
		self.obstacles_move_ticker = 0
		self.food = self.get_random_empty_position()

	def create_map(self):
		if self.level_nr == 1:
			obstacles = []
		elif self.level_nr == 2:
			obstacles = []
			for x in range(COLS):
				for y in range(ROWS):
					if int(COLS * 0.38) < x < int(COLS * 0.62) and int(ROWS * 0.38) < y < int(ROWS * 0.62):
						obstacles.append((x, y))
		elif self.level_nr == 3:
			obstacles = []
			for x in range(COLS):
				for y in range(ROWS):
					if x == 0 or x == COLS - 1 or y == 0 or y == ROWS - 1:
						obstacles.append((x, y))
		elif self.level_nr == 4:
			obstacles = []
			for x in range(COLS):
				for y in range(ROWS):
					if (x == COLS // 4 or x == 3 * COLS // 4) and ROWS // 3 < y < 2 * ROWS // 3:
						obstacles.append((x, y))
					if (y == ROWS // 4 or y == 3 * ROWS // 4) and COLS // 3 < x < 2 * COLS // 3:
						obstacles.append((x, y))
		elif self.level_nr == 5:
			obstacles = []
			for x in range(COLS):
				for y in range(ROWS):
					if (x - 3) % 6 == 0 and (y - 3) % 6 == 0:
						obstacles.append((x, y))
		elif self.level_nr == 6:
			obstacles = []
			for x in range(COLS):
				for y in range(ROWS):
					if x == y and 3 < x < COLS - 4:
						obstacles.append((x, y))
		elif self.level_nr == 7:
			obstacles = []
			for y in range(ROWS):
				obstacles.append((0, y))
		else:
			nr_of_obstacles = self.level_nr * 2
			x, y = self.snake.get_head_pos() # dont generate obstacles at x and y of the head to avoid collision at spawn
			all_squares = [(i,j) for i in range(COLS) for j in range(ROWS) if i != x and j != y]
			obstacles = random.sample(all_squares, nr_of_obstacles)

		return obstacles

	def set_required_score(self):
		lvl_scores_list = [5, 6, 10, 15, 15, 15] # list to manually set level scores
		if self.level_nr < len(lvl_scores_list):
			return self.starting_score + lvl_scores_list[self.level_nr - 1]
		else:
			return self.starting_score + 4 * self.level_nr


	def move_obstacles(self):
		if not (self.level_nr in [7] or self.level_nr > 10):
			return

		if self.obstacles_move_ticker < 5:
			self.obstacles_move_ticker += 1
		else:
			self.obstacles_move_ticker = 0
			moved_obstacles = []
			for obs in self.obstacles:
				x, y = obs
				moved_x = (x + 1) % COLS
				moved_obstacles.append((moved_x, y))
			self.obstacles = moved_obstacles

	def update_score(self):
		score = self.snake.get_length() - 3 + self.starting_score
		if score >= self.required_score:
			self.level_complete = True
			self.snake.move_delay = self.snake.move_delay // 3
		self.score = score

	def set_game_over(self):
		self.game_over = True
		save_hiscore(self.score)

	def check_collision(self):
		head_pos = self.snake.get_head_pos()
		if self.snake.check_body_collision():
			self.set_game_over()
		elif head_pos in self.obstacles:
			self.set_game_over()
		elif head_pos == self.food:
			self.snake.grow()
			self.update_score()
			if not self.level_complete:
				self.food = self.get_random_empty_position()

	def draw_level(self, screen):
		x, y = self.food
		rect = pygame.Rect(BOARD_X + x * CELL_SIZE, BOARD_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
		pygame.draw.rect(screen, RED, rect)
		
		for obstacle in self.obstacles:
			x, y = obstacle
			rect = pygame.Rect(BOARD_X + x * CELL_SIZE, BOARD_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
			pygame.draw.rect(screen, WHITE, rect)

		self.snake.draw(screen)

	def get_random_empty_position(self):
		while True:
			food_x = random.randint(0, COLS - 1)
			food_y = random.randint(0, ROWS - 1)
			if (food_x, food_y) not in self.snake.body and (food_x, food_y) not in self.obstacles:
				return (food_x, food_y)

class Snake:
	def __init__(self):
		self.body = 3 * [(COLS // 3, ROWS // 3)]
		self.direction = (1, 0)
		self.move_delay = 80

	def move(self):
		head_x, head_y = self.get_head_pos()
		dir_x, dir_y = self.direction
		new_head = ((head_x + dir_x) % COLS, (head_y + dir_y) % ROWS)
		new_body = [new_head] + self.body[:-1]
		self.body = new_body

	def get_head_pos(self):
		return self.body[0]

	def grow(self):
		self.body.insert(0, self.get_head_pos())

	def reduce(self):
		self.body = self.body[1:]

	def change_direction(self, new_direction):
		if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
			self.direction = new_direction

	def check_body_collision(self):
		collision = self.get_head_pos() in self.body[2:]
		return collision

	def get_length(self):
		return len(self.body)

	def draw(self, screen):
		for segment in self.body:
			x, y = segment
			if segment == self.get_head_pos():
				color = DARKGREEN
			else:
				color = GREEN
			rect = pygame.Rect(BOARD_X + x * CELL_SIZE, BOARD_Y + y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
			pygame.draw.rect(screen, color, rect)

def load_hiscore():
	# load the previous score if it exists
	try:
		with open(HISCORE_SAVE_FILE, 'rb') as file:
			hiscore = pickle.load(file)
			return hiscore
	except:
		return 0
	
def save_hiscore(score):
	global HISCORE
	if not os.path.exists(HISCORE_SAVE_PATH):
		os.mkdir(HISCORE_SAVE_PATH.replace("hiscore.dat", ""))

	if score > HISCORE:
		HISCORE = score
		with open(HISCORE_SAVE_FILE, 'wb') as file:
			pickle.dump(HISCORE, file)

def draw(screen, level):
		screen.fill(BLACK)
		board_rect = pygame.Rect(BOARD_X, BOARD_Y, COLS * CELL_SIZE, ROWS * CELL_SIZE)
		pygame.draw.rect(screen, (25, 27, 35), board_rect)

		level.draw_level(screen)

		panel_x = BOARD_X + COLS * CELL_SIZE + 22
		screen.blit(font.render("SNAKE", True, WHITE), (panel_x, BOARD_Y + 4))
		screen.blit(small_font.render("LEVEL", True, (165, 170, 185)), (panel_x, BOARD_Y + 55))
		screen.blit(font.render(str(level.level_nr), True, WHITE), (panel_x, BOARD_Y + 78))
		screen.blit(small_font.render("SCORE", True, (165, 170, 185)), (panel_x, BOARD_Y + 125))
		screen.blit(font.render(str(level.score), True, WHITE), (panel_x, BOARD_Y + 148))
		screen.blit(small_font.render("REQUIRED SCORE", True, (165, 170, 185)), (panel_x, BOARD_Y + 195))
		screen.blit(font.render(str(level.required_score), True, WHITE), (panel_x, BOARD_Y + 218))
		screen.blit(small_font.render("HISCORE", True, (165, 170, 185)), (panel_x, BOARD_Y + 265))
		screen.blit(font.render(str(HISCORE), True, WHITE), (panel_x, BOARD_Y + 288))

		if level.game_over:
			overlay = pygame.Surface((COLS * CELL_SIZE, ROWS * CELL_SIZE), pygame.SRCALPHA)
			overlay.fill((0, 0, 0, 175))
			screen.blit(overlay, (BOARD_X, BOARD_Y))
			title = font.render("GAME OVER", True, WHITE)
			hint = small_font.render("Enter to restart", True, WHITE)
			screen.blit(title, title.get_rect(center=board_rect.center))
			screen.blit(hint, hint.get_rect(center=(board_rect.centerx, board_rect.centery + 32)))

		pygame.display.flip()

def main():
	screen = pygame.display.set_mode((WIDTH, HEIGHT))
	pygame.display.set_caption("Snake")
	clock = pygame.time.Clock()
	level = Level(1)
	move_timer = 0

	running = True
	while running:
		dt = clock.tick(FPS)
		move_timer += dt

		if move_timer >= level.snake.move_delay:
			move_timer = 0

			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					running = False
				elif event.type == pygame.KEYDOWN:
					if event.key == pygame.K_ESCAPE:
						running = False
					elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and level.game_over:
						# Restart the game
						level = Level(1)
						move_timer = 0
					elif event.key in (pygame.K_LEFT, pygame.K_a):
						level.snake.change_direction((-1, 0))
					elif event.key in (pygame.K_RIGHT, pygame.K_d):
						level.snake.change_direction((1, 0))
					elif event.key in (pygame.K_UP, pygame.K_w):
						level.snake.change_direction((0, -1))
					elif event.key in (pygame.K_DOWN, pygame.K_s):
						level.snake.change_direction((0, 1))
					break
			if level.level_complete:
				level.snake.move()
				level.snake.reduce()
				if level.snake.get_length() == 0:
					new_level = level.level_nr + 1
					level = Level(new_level, level.required_score)
					move_timer = 0
			elif not level.game_over:
				level.snake.move()
				level.move_obstacles()
				level.check_collision()
			draw(screen, level)
			
	pygame.quit()

if __name__ == "__main__":
	HISCORE = load_hiscore()
	main()

