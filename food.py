import pygame
from constants import *

class Food:
    def __init__(self, energyContent, position):
        self.energyContent = energyContent
        self.position = position
        self.center = (position[0] + 5, position[1] + 5)

    def isOverlapping(self, position):
        return abs(self.position[0] - position[0]) < 10 and abs(self.position[1] - position[1]) < 10

    def draw(self, screen):
        pygame.draw.rect(screen, GREEN, (*self.position, 10, 10))