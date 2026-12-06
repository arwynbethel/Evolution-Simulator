import pygame
import random
import math
from constants import *

class Creature:
    species = "c"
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
        self.age_state = self.ecosystem.trackers[self.species].updateAge(self.age, self.age_max, self.age_state)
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
            self.ecosystem.trackers[self.species].baby += 1
            self.ecosystem.trackers[self.species].addToList(new_creature)
            self.ecosystem.trackers[self.species].updateGeneration(new_creature)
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

    def runAway(self):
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
        if self in self.ecosystem.creatures:
            self.ecosystem.trackers[self.species].updateDeathTrackers(age_state, cause_of_death)
            self.ecosystem.trackers[self.species].removeFromList(self)
            self.ecosystem.trackers[self.species].addDeathDay(self)
            self.ecosystem.creatures.remove(self)

    def draw(self, screen):
        color = BLUE if self.gender == "male" else PINK
        pygame.draw.circle(screen, color, self.position, 10)