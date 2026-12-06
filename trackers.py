class Trackers(object):
    def __init__(self, starting_babies):
        self.deaths = 0
        self.starve = 0
        self.old = 0
        self.eaten = 0
        self.baby = starting_babies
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
        elif cause_of_death == "eaten":
            self.eaten += 1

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