import pygame
import random
import math

pygame.init()

# =====================================
# SETTINGS
# =====================================

WIDTH = 1400
HEIGHT = 900

TILE_SIZE = 20

ROWS = HEIGHT // TILE_SIZE
COLS = WIDTH // TILE_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Artificial Life Simulation")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 28)

# =====================================
# COLORS
# =====================================

GRASS = (60, 170, 60)
DESERT = (210, 180, 90)
FOREST = (30, 110, 30)
WATER = (40, 80, 200)

FOOD_COLOR = (0, 255, 0)

# =====================================
# WORLD
# =====================================

world = []

# MORE HABITABLE WORLD
terrain_choices = [
    "grass",
    "grass",
    "grass",
    "grass",
    "grass",
    "forest",
    "forest",
    "desert",
    "water"
]

for row in range(ROWS):

    row_data = []

    for col in range(COLS):

        terrain = random.choice(terrain_choices)

        row_data.append(terrain)

    world.append(row_data)

# =====================================
# FOOD
# =====================================

foods = []

def spawn_food():

    for i in range(8):

        x = random.randint(0, WIDTH - 1)
        y = random.randint(0, HEIGHT - 1)

        tile_x = x // TILE_SIZE
        tile_y = y // TILE_SIZE

        terrain = world[tile_y][tile_x]

        if terrain == "grass":

            foods.append((x, y))

        elif terrain == "forest":

            if random.randint(1, 3) == 1:

                foods.append((x, y))

# =====================================
# HERBIVORE
# =====================================

class Herbivore:

    def __init__(self):

        self.x = random.randint(50, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)

        self.speed = random.uniform(1.2, 3.0)

        self.vision = random.randint(70, 180)

        self.energy = 100

        self.alive = True

        self.age = 0

        # BEHAVIOR SYSTEM
        self.state = "wander"

        self.fear = 0

        self.memory_food = None

        self.target_predator = None

        self.state_timer = 0

        self.direction_x = random.uniform(-1, 1)
        self.direction_y = random.uniform(-1, 1)

    def move(self):

        self.age += 1
        self.state_timer += 1

        # =================================
        # TILE INFO
        # =================================

        tile_x = max(
            0,
            min(COLS - 1, int(self.x // TILE_SIZE))
        )

        tile_y = max(
            0,
            min(ROWS - 1, int(self.y // TILE_SIZE))
        )

        terrain = world[tile_y][tile_x]

        current_speed = self.speed

        # =================================
        # TERRAIN EFFECTS
        # =================================

        if terrain == "desert":

            self.energy -= 0.05

        elif terrain == "forest":

            current_speed *= 0.8

        elif terrain == "water":

            current_speed *= 0.5
            self.energy -= 0.12

        # =================================
        # FEAR DECAY
        # =================================

        self.fear *= 0.98

        # =================================
        # FIND PREDATOR
        # =================================

        nearest_predator = None
        predator_distance = 999999

        for predator in predators:

            if predator.alive:

                dx = predator.x - self.x
                dy = predator.y - self.y

                distance = math.sqrt(dx**2 + dy**2)

                if distance < predator_distance:

                    predator_distance = distance
                    nearest_predator = predator

        # =================================
        # FEAR RESPONSE
        # =================================

        if nearest_predator and predator_distance < 140:

            self.fear += 4

            self.target_predator = nearest_predator

            self.state = "escape"

            self.state_timer = 0

        self.fear = min(100, self.fear)

        # =================================
        # HUNGER PRIORITY
        # =================================

        if self.energy < 40 and self.state != "escape":

            self.state = "search_food"

        # =================================
        # STATE MACHINE
        # =================================

        # ESCAPE
        if self.state == "escape":

            if self.target_predator and self.target_predator.alive:

                dx = self.x - self.target_predator.x
                dy = self.y - self.target_predator.y

                distance = math.sqrt(dx**2 + dy**2)

                if distance != 0:

                    # REDUCED ESCAPE POWER
                    escape_speed = current_speed * 1.35

                    if self.energy < 25:

                        escape_speed *= 1.2

                    self.x += (dx / distance) * escape_speed
                    self.y += (dy / distance) * escape_speed

            if self.fear < 10:

                self.state = "wander"

        # SEARCH FOOD
        elif self.state == "search_food":

            nearest_food = None
            nearest_food_distance = 999999

            for food in foods:

                dx = food[0] - self.x
                dy = food[1] - self.y

                distance = math.sqrt(dx**2 + dy**2)

                if (
                    distance < nearest_food_distance
                    and distance <= self.vision
                ):

                    nearest_food_distance = distance
                    nearest_food = food

            # FOOD FOUND
            if nearest_food:

                self.memory_food = nearest_food

                dx = nearest_food[0] - self.x
                dy = nearest_food[1] - self.y

                distance = math.sqrt(dx**2 + dy**2)

                if distance != 0:

                    self.x += (dx / distance) * current_speed
                    self.y += (dy / distance) * current_speed

            # FOOD MEMORY
            elif self.memory_food:

                dx = self.memory_food[0] - self.x
                dy = self.memory_food[1] - self.y

                distance = math.sqrt(dx**2 + dy**2)

                if distance != 0:

                    self.x += (dx / distance) * current_speed * 0.8
                    self.y += (dy / distance) * current_speed * 0.8

                if distance < 15:

                    self.memory_food = None
                    self.state = "wander"

            # RANDOM SEARCH
            else:

                self.x += self.direction_x * current_speed
                self.y += self.direction_y * current_speed

        # WANDER
        elif self.state == "wander":

            self.x += self.direction_x * current_speed * 0.6
            self.y += self.direction_y * current_speed * 0.6

            if random.randint(1, 100) == 1:

                self.direction_x = random.uniform(-1, 1)
                self.direction_y = random.uniform(-1, 1)

            if random.randint(1, 200) == 1:

                self.state = "search_food"

        # =================================
        # WALLS
        # =================================

        if self.x <= 5 or self.x >= WIDTH - 5:

            self.direction_x *= -1

        if self.y <= 5 or self.y >= HEIGHT - 5:

            self.direction_y *= -1

        self.x = max(0, min(WIDTH - 1, self.x))
        self.y = max(0, min(HEIGHT - 1, self.y))

        # =================================
        # ENERGY
        # =================================

        self.energy -= 0.03 * self.speed

        self.energy -= 0.01 * (self.vision / 100)

        self.energy -= self.fear * 0.002

        # =================================
        # EAT
        # =================================

        for food in foods[:]:

            dx = food[0] - self.x
            dy = food[1] - self.y

            distance = math.sqrt(dx**2 + dy**2)

            if distance < 10:

                self.energy += 30

                if food in foods:

                    foods.remove(food)

                self.memory_food = None

                self.state = "wander"

                break

        # =================================
        # REPRODUCTION
        # =================================

        if self.energy >= 180:

            self.energy -= 70

            child = Herbivore()

            child.x = self.x
            child.y = self.y

            child.speed = max(
                0.8,
                min(
                    5,
                    self.speed + random.uniform(-0.25, 0.25)
                )
            )

            child.vision = max(
                40,
                min(
                    250,
                    self.vision + random.randint(-15, 15)
                )
            )

            herbivores.append(child)

        # =================================
        # DEATH
        # =================================

        if self.age > random.randint(5000, 9000):

            self.alive = False

        if self.energy <= 0:

            self.alive = False

    def draw(self):

        red = int(min(255, self.fear * 2.5))

        green = min(255, int(self.vision))

        blue = min(255, int(self.speed * 60))

        pygame.draw.circle(
            screen,
            (red, green, blue),
            (int(self.x), int(self.y)),
            5
        )

# =====================================
# PREDATOR
# =====================================

class Predator:

    def __init__(self):

        self.x = random.randint(50, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)

        self.speed = random.uniform(2.0, 4.0)

        self.energy = 140

        self.alive = True

        self.age = 0

        self.vision = 240

        # NEW EVOLUTION TRAIT
        self.hunt_efficiency = random.uniform(1.0, 1.5)

        self.state = "wander"

        self.target = None

        self.memory_target_position = None

        self.state_timer = 0

        self.direction_x = random.uniform(-1, 1)
        self.direction_y = random.uniform(-1, 1)

    def move(self):

        self.age += 1
        self.state_timer += 1

        tile_x = max(
            0,
            min(COLS - 1, int(self.x // TILE_SIZE))
        )

        tile_y = max(
            0,
            min(ROWS - 1, int(self.y // TILE_SIZE))
        )

        terrain = world[tile_y][tile_x]

        current_speed = self.speed

        # =================================
        # TERRAIN
        # =================================

        if terrain == "forest":

            current_speed *= 0.9

        elif terrain == "water":

            current_speed *= 0.7
            self.energy -= 0.04

        # =================================
        # FIND TARGET
        # =================================

        if self.state == "wander":

            nearest_target = None
            nearest_distance = 999999

            for herbivore in herbivores:

                if herbivore.alive:

                    dx = herbivore.x - self.x
                    dy = herbivore.y - self.y

                    distance = math.sqrt(dx**2 + dy**2)

                    if (
                        distance < nearest_distance
                        and distance < self.vision
                    ):

                        nearest_distance = distance
                        nearest_target = herbivore

            if nearest_target:

                self.target = nearest_target
                self.state = "hunt"
                self.state_timer = 0

        # =================================
        # HUNT
        # =================================

        if self.state == "hunt":

            if self.target and self.target.alive:

                self.memory_target_position = (
                    self.target.x,
                    self.target.y
                )

                dx = self.target.x - self.x
                dy = self.target.y - self.y

                distance = math.sqrt(dx**2 + dy**2)

                if distance != 0:

                    self.x += (dx / distance) * current_speed * 1.2
                    self.y += (dy / distance) * current_speed * 1.2

                # ATTACK
                if distance < 10:

                    if random.randint(1, 100) > 20:

                        self.target.alive = False

                        self.energy += (
                            60 * self.hunt_efficiency
                        )

                        self.state = "wander"

                        self.target = None

                # MORE PERSISTENT HUNTING
                if self.state_timer > 900:

                    self.state = "wander"
                    self.target = None

            else:

                if self.memory_target_position:

                    dx = (
                        self.memory_target_position[0]
                        - self.x
                    )

                    dy = (
                        self.memory_target_position[1]
                        - self.y
                    )

                    distance = math.sqrt(dx**2 + dy**2)

                    if distance != 0:

                        self.x += (dx / distance) * current_speed
                        self.y += (dy / distance) * current_speed

                    if distance < 15:

                        self.state = "wander"

        # =================================
        # WANDER
        # =================================

        if self.state == "wander":

            self.x += self.direction_x * current_speed * 0.7
            self.y += self.direction_y * current_speed * 0.7

            if random.randint(1, 120) == 1:

                self.direction_x = random.uniform(-1, 1)
                self.direction_y = random.uniform(-1, 1)

        # =================================
        # WALLS
        # =================================

        if self.x <= 5 or self.x >= WIDTH - 5:

            self.direction_x *= -1

        if self.y <= 5 or self.y >= HEIGHT - 5:

            self.direction_y *= -1

        self.x = max(0, min(WIDTH - 1, self.x))
        self.y = max(0, min(HEIGHT - 1, self.y))

        # =================================
        # ENERGY
        # =================================

        # REDUCED ENERGY DRAIN
        self.energy -= 0.06 * self.speed

        # =================================
        # REPRODUCTION
        # =================================

        if self.energy >= 260:

            self.energy -= 120

            child = Predator()

            child.x = self.x
            child.y = self.y

            child.speed = max(
                1,
                min(
                    6,
                    self.speed + random.uniform(-0.2, 0.2)
                )
            )

            predators.append(child)

        # =================================
        # DEATH
        # =================================

        if self.age > random.randint(4000, 7000):

            self.alive = False

        if self.energy <= 0:

            self.alive = False

    def draw(self):

        red = min(255, int(self.speed * 60))

        pygame.draw.circle(
            screen,
            (red, 0, 0),
            (int(self.x), int(self.y)),
            7
        )

# =====================================
# CREATE POPULATIONS
# =====================================

herbivores = []

# MORE BIOMASS
for i in range(70):

    herbivores.append(Herbivore())

predators = []

for i in range(5):

    predators.append(Predator())

# =====================================
# MAIN LOOP
# =====================================

running = True

while running:

    clock.tick(60)

    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

    # FOOD SPAWN
    if random.randint(1, 2) == 1:

        spawn_food()

    if len(foods) > 700:

        foods.pop(0)

    # =====================================
    # DRAW WORLD
    # =====================================

    for row in range(ROWS):

        for col in range(COLS):

            terrain = world[row][col]

            color = GRASS

            if terrain == "grass":
                color = GRASS

            elif terrain == "desert":
                color = DESERT

            elif terrain == "forest":
                color = FOREST

            elif terrain == "water":
                color = WATER

            pygame.draw.rect(
                screen,
                color,
                (
                    col * TILE_SIZE,
                    row * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE
                )
            )

    # FOOD
    for food in foods:

        pygame.draw.circle(
            screen,
            FOOD_COLOR,
            (int(food[0]), int(food[1])),
            2
        )

    # HERBIVORES
    for herbivore in herbivores:

        if herbivore.alive:

            herbivore.move()

            herbivore.draw()

    # PREDATORS
    for predator in predators:

        if predator.alive:

            predator.move()

            predator.draw()

    # REMOVE DEAD
    herbivores = [h for h in herbivores if h.alive]

    predators = [p for p in predators if p.alive]

    # =====================================
    # UI
    # =====================================

    herbivore_text = font.render(
        f"Herbivores: {len(herbivores)}",
        True,
        (255, 255, 255)
    )

    predator_text = font.render(
        f"Predators: {len(predators)}",
        True,
        (255, 255, 255)
    )

    food_text = font.render(
        f"Food: {len(foods)}",
        True,
        (255, 255, 255)
    )

    screen.blit(herbivore_text, (10, 10))
    screen.blit(predator_text, (10, 40))
    screen.blit(food_text, (10, 70))

    pygame.display.update()

pygame.quit()