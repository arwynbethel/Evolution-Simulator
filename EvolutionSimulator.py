import pygame
import random
from pygame.locals import *
import math

# TODO: THE BIG ONE. Implement mesa

# TODO: Creature class:
#       Increase energy for babies and decrease for elderly
#       same for speed
#       babies increased hunger deterioration and lower threshold for death
#       elderly slower hunger deterioration and lower threshold for death
#       introduce size value and tie to age
#       possibly add a miltiplier for size tied to eating and speed
#       different reproduction cooldown for sexes
#       buttons or boxes to change variables in game
#       risk of pre-programmed spontaneous mutation events which may be mutated 
#       further once unlocked. start with visual only to track spread.
#       track reproduction deaths

# TODO: Controls and visuals:
#       speed button. change clock speed variable.
#       pause button
#       more constant to variable conversions in functions to allow easy value 
#       changes at top of file
#       average stats tracking and display on screen
#       add more granular data display eg death type + age combo

# TODO: New classes:
#       Predator class 
#       modify eating related defs to trigger die on the creature eaten and add 
#       to death tracking and death type tracking 
#       Examine hunger maths to calculate slower hunger deterioration for 
#       predator. 

# TODO: Environment:
#       water terain
#       swimming ability: negative multiplier on speed (not base speed) and 
#       energy drain.
#       some sort of tracking time in water vs time on land to affect swimming 
#       ability variable. Seperate multiplier for walking ability depending on 
#       water time hitting a threshold. This one also tied to reproduction 
#       mutation to give a head start one way or the other.
#       plankton class for water food. plentiful but not filling, inscentivising 
#       fast + lower energy drain inscentivising primarily water based living
#       vary plant spawning by terrain, closer to water = faster to incentivise 
#       competition and draw in predators
#       other terrains + associated multipliers and mutations
#       season system tied to fps counting like age counter. Will need other 
#       behaviours to make worthwhile, maybe hibernation chance tied to 
#       mutateable temperature thresholds that reduces energy drain while plant 
#       grow rate is reduced by tied to temperature thresholds. 

# TODO: Increase performance, baby orgy toggle

pygame.init()

SCREEN_WIDTH, SCREEN_HEIGHT = 1000, 750
WINDOW_W, WINDOW_H = 1280, 720
SIM_X = (WINDOW_W - SCREEN_WIDTH) // 2
SIM_Y = (WINDOW_H - SCREEN_HEIGHT) // 2
screen = pygame.display.set_mode((WINDOW_W, WINDOW_H), pygame.FULLSCREEN | pygame.SCALED)
virtual_screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

# TODO colour variation with breeding
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREY = (200, 200, 200)
BLUE = (0, 0, 255) # for male creatures
PINK = (255, 105, 180) # for female creatures
PURPLE = (128, 0, 128)
YELLOW = (255, 191, 0)
GREEN = (0, 255, 0) # for food

# screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Evo sim")
clock = pygame.time.Clock()
font = pygame.font.Font("freesansbold.ttf", 15)
reset_button = pygame.Rect(20, 20, 75, 30)

REPRODUCTION_DISTANCE_THRESHOLD = 10
ENERGY_THRESHOLD_FOR_DEATH = -300 # TODO reproduction mutatio
HUNGER_SEEK_THRESHOLD = 30
REPRODUCTION_COOLDOWN = 280 # TODO reproduction mutation + life stages
REPRODUCTION_COOLDOWN_MODIFIER = 5
MAX_FOOD_COUNT = 100
STARTING_CREATURES = 20
STARTING_PREDATORS = 10
STARTING_FOOD = 100
FOOD_ENERGY = (5, 10)
FOOD_SPAWN_RATE = 0.3
FPS = 30

class Trackers(object):
    def __init__(self):
        self.deaths = 0
        self.starve = 0
        self.old = 0
        self.baby = STARTING_CREATURES
        self.adult = 0
        self.elderly = 0
        self.life = [0]
        self.speed = [0]
        self.deathDay = [0]
        self.generation = 0

    def updateDeathTrackers(self, age_state, cause_of_death):
        self.deaths += 1
        if age_state == 1:
            self.baby -= 1
        elif age_state == 2:
            self.adult -= 1
        elif age_state == 3:
            self.elderly -= 1
        if cause_of_death == "hunger":
            self.starve += 1
        elif cause_of_death == "old":
            self.old += 1

    def updateAge(self, age, age_max, age_state):
        if age < age_max // 4:
            new_state = 1
        elif age <= age_max // 4 * 3:
            new_state = 2
        else:
            new_state = 3
            
        if new_state != age_state:
            if age_state == 1:
                self.baby -=1
            elif age_state == 2:
                self.adult -= 1
            else:
                self.elderly -= 1 

            if new_state == 1:
                self.baby += 1
            elif new_state == 2:
                self.adult += 1
            else:
                self.elderly += 1

        return new_state

    def addToList(self, creature):
        self.life.append(creature.age_max)
        self.speed.append(creature.base_speed)

    def removeFromList(self, creature):
        self.life.remove(creature.age_max)
        self.speed.remove(creature.base_speed)

    def addDeathDay(self, creature):
        self.deathDay.append(creature.age)

    def updateGeneration(self, creature):
        old_gen = self.generation
        new_gen = creature.generation
        if new_gen > old_gen:
            self.generation = new_gen


class Creature:
    def __init__(self, ecosystem, energy, position, gender=None, generation=0, age=0):
        self.ecosystem = ecosystem
        self.energy = energy
        self.position = position
        self.gender = gender if gender else random.choice(["male", "female"])
        self.generation = generation
        self.hunger = 0
        self.base_speed = 1
        self.speed = 1
        self.reproduction_cooldown = 0
        self.age = 0
        self.age_max = random.randint(600, 1800) # TODO make into a constant
        self.age_state = 1
        self.prev_age_state = 1
        self.angle = random.uniform(0, 2 * math.pi)

    def update(self):
        self.hunger += 1
        self.adjust_speed_based_on_hunger() 
        if self.reproduction_cooldown > 0:
            self.reproduction_cooldown -= 1
        self.energy -= 0.5 + 0.1 * self.speed # TODO the 0.1 can be lowered to reduce energy expendeture when sprinting. Could make that mutateable
        if self.energy <= ENERGY_THRESHOLD_FOR_DEATH:
            self.die(self.age_state, "hunger")
            return
        self.age += 1
        self.age_state = self.ecosystem.trackers.updateAge(self.age, self.age_max, self.age_state)
        if self.age >= self.age_max:
            self.die(self.age_state, "old")
            return

    def adjust_speed_based_on_hunger(self):
        self.speed = self.base_speed * min(5, 1 + self.hunger / 100)

    def seekFood(self, foods):
        if self.hunger < HUNGER_SEEK_THRESHOLD or not foods:
            self.moveRandomly()
            return

        if self.age_state > 1 and self.hunger >= 50 and self.reproduction_cooldown <= 0:
            potential_partners = [c for c in self.ecosystem.creatures 
                                  if c.gender != self.gender 
                                  and c.reproduction_cooldown <= 0
                                  and c.age_state > 1]
            if potential_partners:
                partner = min(potential_partners, key=lambda c: self.distance_to(c.position))
                if self.distance_to(partner.position) <= REPRODUCTION_DISTANCE_THRESHOLD:
                    self.reproduce(partner)
                    return
                self.moveTowards(partner.position); return

        food_target = min(foods, key=lambda x: self.distance_to(x.center))
        self.moveTowards(food_target.center)
        if food_target.isOverlapping(self.position):
            self.eat_food(food_target)
            self.ecosystem.foods.remove(food_target)

    def reproduce(self, other_creature):
        if self.gender == other_creature.gender or self.reproduction_cooldown > 0 or other_creature.reproduction_cooldown > 0:
            return

        if self.age_state == 3 and other_creature.age_state == 3:
            if random.random() < 0.75:
                return
        elif self.age_state == 3 or other_creature.age_state == 3:
            if random.random() < 0.5:
                return

        if self.gender == "male":
            if self.age_state == 3:
                self.reproduction_cooldown = (REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER) * 3
                other_creature.reproduction_cooldown = REPRODUCTION_COOLDOWN * 3
            else:
                self.reproduction_cooldown = REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER
                other_creature.reproduction_cooldown = REPRODUCTION_COOLDOWN
        else:
            if self.age_state == 3:
                self.reproduction_cooldown = REPRODUCTION_COOLDOWN * 3
                other_creature.reproduction_cooldown = (REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER) * 3
            else:
                self.reproduction_cooldown = REPRODUCTION_COOLDOWN 
                other_creature.reproduction_cooldown = REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER
         
        offspring_count = random.randint(1, 3)
        for _ in range(offspring_count):
            new_position = ((self.position[0] + other_creature.position[0]) // 2, (self.position[1] + other_creature.position[1]) // 2)
            new_energy = max(10, int((self.energy + other_creature.energy) / 4 * random.uniform(0.9, 1.1)))

            parent_average = (self.base_speed + other_creature.base_speed) / 2
            mutation_chance = 0.5
            speed_mutation_factor = random.uniform(0.8, 1.2)
            new_speed = parent_average * speed_mutation_factor if random.random() < mutation_chance else parent_average

            new_creature = Creature(self.ecosystem, new_energy, new_position, generation=self.generation + 1)
            new_creature.base_speed = new_speed
            self.ecosystem.creatures.append(new_creature)
            self.ecosystem.trackers.baby += 1
            self.ecosystem.trackers.addToList(new_creature)
            self.ecosystem.trackers.updateGeneration(new_creature)
            if self.gender == "male":
                self.energy -= (new_creature.energy / 3)
                other_creature.energy -= ((new_creature.energy / 3) * 2)
            else:
                self.energy -= ((new_creature.energy / 3) * 2)
                other_creature.energy -= (new_creature.energy / 3)

    def moveRandomly(self):
        self.angle += random.uniform(-0.3, 0.3)
        new_x = self.position[0] + math.cos(self.angle) * self.speed
        new_y = self.position[1] + math.sin(self.angle) * self.speed
        if new_x < 0 or new_x > SCREEN_WIDTH:
            self.angle = math.pi - self.angle
        if new_y < 0 or new_y > SCREEN_HEIGHT:
            self.angle = -self.angle
        self.position = (max(0, min(SCREEN_WIDTH, new_x)),
                         max(0, min(SCREEN_HEIGHT, new_y)))

    def moveTowards(self, target_position):
        dx, dy = target_position[0] - self.position[0], target_position[1] - self.position[1]
        distance = max(1, self.distance_to(target_position))
        step_x, step_y = dx / distance * self.speed, dy / distance * self.speed
        self.position = (max(0, min(SCREEN_WIDTH, self.position[0] + step_x)),
                         max(0, min(SCREEN_HEIGHT, self.position[1] + step_y)))

    def distance_to(self, position):
        return ((self.position[0] - position[0]) ** 2 + (self.position[1] - position[1]) ** 2) ** 0.5

    def eat_food(self, food):
        self.energy += food.energyContent # TODO either implement energy max or tie to size and lower speed
        self.hunger = max(0, self.hunger - 50) # TODO more food sources, vary how much hunger

    def die(self, age_state, cause_of_death):
        self.ecosystem.trackers.updateDeathTrackers(age_state, cause_of_death)
        if self in self.ecosystem.creatures:
            self.ecosystem.trackers.removeFromList(self)
            self.ecosystem.trackers.addDeathDay(self)
            self.ecosystem.creatures.remove(self)

    def draw(self, screen):
        color = BLUE if self.gender == "male" else PINK
        pygame.draw.circle(screen, color, self.position, 10)

class Predator:
    def __init__(self, ecosystem, energy, position, gender=None, generation=0, age=0):
        self.ecosystem = ecosystem
        self.energy = energy
        self.position = position
        self.gender = gender if gender else random.choice(["male", "female"])
        self.generation = generation 
        self.hunger = 0
        self.base_speed = 1
        self.speed = 1
        self.reproduction_cooldown = 0
        self.age = 0
        self.age_max = random.randint(600, 1800)
        self.age_state = 1
        self.prev_age_state = 1
        self.angle = random.uniform(0, 2 * math.pi)

    def update(self):
        self.hunger += 1
        self.adjust_speed_based_on_hunger()
        if self.reproduction_cooldown > 0:
            self.reproduction_cooldown -= 1
        self.energy -= 0.5 + 0.1 * self.speed
        if self.energy <= ENERGY_THRESHOLD_FOR_DEATH:
            self.die(self.age_state, "hunger") # TODO seperate data tracking
            return
        self.age += 1
        self.age_state = self.ecosystem.trackers.updateAge(self.age, self.age_max, self.age_state)
        if self.age >= self.age_max:
            self.die(self.age_state, "old")
            return

    def adjust_speed_based_on_hunger(self):
        self.speed = self.base_speed * min(5, 1 + self.hunger / 100)

    def seekFood(self, foods): # TODO make creatures edible
        if self.hunger < HUNGER_SEEK_THRESHOLD or not foods:
            self.moveRandomly()
            return

        if self.age_state > 1 and self.hunger >= 50 and self.reproduction_cooldown <= 0: # TODO put energy threshold on reproducing
            potential_partners = [c for c in self.ecosystem.predators 
                                  if c.gender != self.gender 
                                  and c.reproduction_cooldown <= 0
                                  and c.age_state > 1]
            if potential_partners:
                partner = min(potential_partners, key=lambda c: self.distance_to(c.position))
                if self.distance_to(partner.position) <= REPRODUCTION_DISTANCE_THRESHOLD:
                    self.reproduce(partner)
                    return
                self.moveTowards(partner.position); return

        food_target = min(foods, key=lambda x: self.distance_to(x.center))
        self.moveTowards(food_target.center)
        if food_target.isOverlapping(self.position):
            self.eat_food(food_target)
            self.ecosystem.foods.remove(food_target)

    def reproduce(self, other_creature):
        if self.gender == other_creature.gender or self.reproduction_cooldown > 0 or other_creature.reproduction_cooldown > 0:
            return

        if self.age_state == 3 and other_creature.age_state == 3:
            if random.random() < 0.75:
                return
        elif self.age_state == 3 or other_creature.age_state == 3:
            if random.random() < 0.5:
                return
            
        if self.gender == "male":
            if self.age_state == 3:
                self.reproduction_cooldown = (REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER) * 3 
                other_creature.reproduction_cooldown = REPRODUCTION_COOLDOWN * 3
            else:
                self.reproduction_cooldown = REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER
                other_creature.reproduction_cooldown = REPRODUCTION_COOLDOWN
        else:
            if self.age_state == 3:
                self.reproduction_cooldown = REPRODUCTION_COOLDOWN * 3
                other_creature.reproduction_cooldown = (REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER) * 3
            else:
                self.reproduction_cooldown = REPRODUCTION_COOLDOWN
                other_creature.reproduction_cooldown = REPRODUCTION_COOLDOWN / REPRODUCTION_COOLDOWN_MODIFIER

        offspring_count = random.randint(1, 3) # TODO make mutateable and adjustable
        for _ in range(offspring_count):
            new_position = ((self.position[0] + other_creature.position[0]) // 2, (self.position[1] + other_creature.position[1]) // 2)
            new_energy = max(10, int((self.energy + other_creature.energy) / 4 * random.uniform(0.9, 1.1)))

            parent_average = (self.base_speed + other_creature.base_speed) / 2
            mutation_chance = 0.5
            speed_mutation_factor = random.uniform(0.8, 1.2)
            new_speed = parent_average * speed_mutation_factor if random.random() < mutation_chance else parent_average

            new_creature = Predator(self.ecosystem, new_energy, new_position, generation=self.generation + 1)
            new_creature.base_speed = new_speed
            self.ecosystem.predators.append(new_creature)
            self.ecosystem.trackers.baby += 1
            self.ecosystem.trackers.addToList(new_creature)
            self.ecosystem.trackers.updateGeneration(new_creature)
            if self.gender == "male":
                self.energy -= (new_creature.energy / 3)
                other_creature.energy -= ((new_creature.energy / 3) * 2)
            else:
                self.energy -= ((new_creature.energy / 3) * 2)
                other_creature.energy -= (new_creature.energy / 3)

    def moveRandomly(self):
        self.angle += random.uniform(-0.3, 0.3)
        new_x = self.position[0] + math.cos(self.angle) * self.speed
        new_y = self.position[1] + math.sin(self.angle) * self.speed
        if new_x < 0 or new_x > SCREEN_WIDTH:
            self.angle = math.pi - self.angle
        if new_y < 0 or new_y > SCREEN_HEIGHT:
            self.angle = -self.angle
        self.position = (max(0, min(SCREEN_WIDTH, new_x)),
                         max(0, min(SCREEN_HEIGHT, new_y)))

    def moveTowards(self, target_position):
        dx, dy = target_position[0] - self.position[0], target_position[1] - self.position[1]
        distance = max(1, self.distance_to(target_position))
        step_x, step_y = dx / distance * self.speed, dy / distance * self.speed
        self.position = (max(0, min(SCREEN_WIDTH, self.position[0] + step_x)),
                         max(0, min(SCREEN_HEIGHT, self.position[1] + step_y)))

    def distance_to(self, position):
        return ((self.position[0] - position[0]) ** 2 + (self.position[1] - position[1]) ** 2) ** 0.5

    def eat_food(self, food):
        self.energy += food.energyContent
        self.hunger = max(0, self.hunger - 50)

    def die(self, age_state, cause_of_death):
        self.ecosystem.trackers.updateDeathTrackers(age_state, cause_of_death)
        if self in self.ecosystem.predators:
            self.ecosystem.trackers.removeFromList(self)
            self.ecosystem.trackers.addDeathDay(self)
            self.ecosystem.predators.remove(self)

    def draw(self, screen):
        color = PURPLE if self.gender == "male" else YELLOW # TODO define these as constants
        pygame.draw.circle(screen, color, self.position, 10)

class Food:
    def __init__(self, energyContent, position):
        self.energyContent = energyContent
        self.position = position
        self.center = (position[0] + 5, position[1] + 5)

    def isOverlapping(self, position):
        return abs(self.position[0] - position[0]) < 10 and abs(self.position[1] - position[1]) < 10

    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, (*self.position, 10, 10))

class Ecosystem:
    def __init__(self):
        self.trackers = Trackers()
        self.creatures = []
        self.predators = []
        for _ in range(STARTING_CREATURES):
            c = Creature(self, 100, (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)))
            self.creatures.append(c)
            self.trackers.addToList(c)
        for _ in range(STARTING_PREDATORS):
            p = Predator(self, 100, (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)))
            self.predators.append(p)
            self.trackers.addToList(p)
        self.foods = []
        for _ in range(STARTING_FOOD):
            self.add_food()

    def add_food(self):
        x, y = random.randint(0, SCREEN_WIDTH - 10), random.randint(0, SCREEN_HEIGHT - 10)
        self.foods.append(Food(random.randint(*FOOD_ENERGY), (x, y)))

    def spawn_food(self):
        max_food_count = MAX_FOOD_COUNT
        if len(self.foods) < max_food_count and random.random() < FOOD_SPAWN_RATE:
            self.add_food()

    def manage(self):
        for creature in self.creatures[:]:
            if creature not in self.creatures:
                continue
            creature.update()
            if creature in self.creatures:
                creature.seekFood(self.foods)
        for predator in self.predators[:]:
            if predator not in self.predators:
                continue
            predator.update()
            if predator in self.predators:
                predator.seekFood(self.foods)
        self.spawn_food()

ecosystem = Ecosystem()

running = True
while running:
    for event in pygame.event.get():
        if event.type == QUIT:
            running = False
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            running = False
        if event.type == MOUSEBUTTONDOWN and event.button == 1:
            if reset_button.collidepoint(event.pos):
                ecosystem = Ecosystem()

    ecosystem.manage()

    virtual_screen.fill(WHITE)

    for creature in ecosystem.creatures:
        creature.draw(virtual_screen)
    for predator in ecosystem.predators:
        predator.draw(virtual_screen)
    for food in ecosystem.foods:
        food.draw(virtual_screen)

    screen.fill((30, 30, 30))
    screen.blit(virtual_screen, (SIM_X, SIM_Y))

    value_life = ecosystem.trackers.life[1:]
    av_life = round((sum(value_life) / len(value_life)) / FPS) if value_life else 0
    value_speed = ecosystem.trackers.speed[1:]
    av_speed = round(sum(value_speed) / len(value_speed), 2) if value_speed else 0
    value_deathDay = ecosystem.trackers.deathDay[1:]
    av_deathDay = round((sum(value_deathDay) / len(value_deathDay)) / FPS) if value_deathDay else 0
    gen = ecosystem.trackers.generation + 1

    stats = [
        "Creatures: " + str(len(ecosystem.creatures)),
        "Predators: " + str(len(ecosystem.predators)),
        "Babies: " + str(ecosystem.trackers.baby),
        "Adults: " + str(ecosystem.trackers.adult),
        "Elderly: " + str(ecosystem.trackers.elderly),
        "Generations: " + str(gen),
        "",
        "Died: " + str(ecosystem.trackers.deaths),
        "Starvation: " + str(ecosystem.trackers.starve),
        "Old age: " + str(ecosystem.trackers.old),
        "",
        "Av. max lifespan: ",
        str(av_life) + " seconds",
        "Av. lifespan: ",
        str(av_deathDay) + " seconds",
        "Av. base speed: ",
        str(av_speed),
    ]
    y = 20

    right_x = SIM_X + SCREEN_WIDTH + 10
    for line in stats:
        text = font.render(line, True, WHITE)
        screen.blit(text, (right_x, y))
        y += font.get_linesize()

    pygame.draw.rect(screen, (GREY), reset_button)
    label = font.render("Reset", True, BLACK)
    screen.blit(label, (reset_button.x + 16, reset_button.y + 8))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()