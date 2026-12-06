import random
from trackers import Trackers
from creatures import Creature
from predators import Predator
from food import Food
from constants import *

class Ecosystem:
    def __init__(self):
        self.trackers = {"c": Trackers(STARTING_CREATURES), "p": Trackers(STARTING_PREDATORS)}
        self.creatures = []
        self.predators = []
        for _ in range(STARTING_CREATURES):
            c = Creature(self, 100, (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)))
            self.creatures.append(c)
            self.trackers[c.species].addToList(c)
        for _ in range(STARTING_PREDATORS):
            p = Predator(self, 100, (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)))
            self.predators.append(p)
            self.trackers[p.species].addToList(p)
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
                predator.seekFood(self.creatures)
        self.spawn_food()