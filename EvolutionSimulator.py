import pygame
import random
from pygame.locals import *
import math
from ecosystem import Ecosystem
from trackers import Trackers
from constants import *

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

screen = pygame.display.set_mode((WINDOW_W, WINDOW_H), pygame.FULLSCREEN | pygame.SCALED)
virtual_screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))



# screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Evo sim")
clock = pygame.time.Clock()
font = pygame.font.Font("freesansbold.ttf", 15)
reset_button = pygame.Rect(20, 20, 75, 30)
slow_button = pygame.Rect(20, 50, 30, 30)
normal_button = pygame.Rect(50, 50, 30, 30)
fast_button = pygame.Rect(80, 50, 30, 30)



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
            if slow_button.collidepoint(event.pos):
                FPS = 15
            if normal_button.collidepoint(event.pos):
                FPS = 30
            if fast_button.collidepoint(event.pos):
                FPS = 60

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

    value_life_c = ecosystem.trackers["c"].life[1:]
    av_life_c = round((sum(value_life_c) / len(value_life_c)) / FPS) if value_life_c else 0
    value_speed_c = ecosystem.trackers["c"].speed[1:]
    av_speed_c = round(sum(value_speed_c) / len(value_speed_c), 2) if value_speed_c else 0
    value_deathDay_c = ecosystem.trackers["c"].deathDay[1:]
    av_deathDay_c = round((sum(value_deathDay_c) / len(value_deathDay_c)) / FPS) if value_deathDay_c else 0
    gen_c = ecosystem.trackers["c"].generation + 1

    value_life_p = ecosystem.trackers["p"].life[1:]
    av_life_p = round((sum(value_life_p) / len(value_life_p)) / FPS) if value_life_p else 0
    value_speed_p = ecosystem.trackers["p"].speed[1:]
    av_speed_p = round(sum(value_speed_p) / len(value_speed_p), 2) if value_speed_p else 0
    value_deathDay_p = ecosystem.trackers["p"].deathDay[1:]
    av_deathDay_p = round((sum(value_deathDay_p) / len(value_deathDay_p)) / FPS) if value_deathDay_p else 0
    gen_p = ecosystem.trackers["p"].generation + 1

    stats = [
        "Creatures",
        "Alive: " + str(len(ecosystem.creatures)),
        "Babies: " + str(ecosystem.trackers["c"].baby),
        "Adults: " + str(ecosystem.trackers["c"].adult),
        "Elderly: " + str(ecosystem.trackers["c"].elderly),
        "Generations: " + str(gen_c),
        "",
        "Died: " + str(ecosystem.trackers["c"].deaths),
        "Starvation: " + str(ecosystem.trackers["c"].starve),
        "Old age: " + str(ecosystem.trackers["c"].old),
        "Eaten: " + str(ecosystem.trackers["c"].eaten),
        "",
        "Av. max lifespan: ",
        str(av_life_c) + " seconds",
        "Av. lifespan: ",
        str(av_deathDay_c) + " seconds",
        "Av. base speed: ",
        str(av_speed_c),
        "",
        "",
        "Predators",
        "Alive: " + str(len(ecosystem.predators)),
        "Babies: " + str(ecosystem.trackers["p"].baby),
        "Adults: " + str(ecosystem.trackers["p"].adult),
        "Elderly: " + str(ecosystem.trackers["p"].elderly),
        "Generations: " + str(gen_p),
        "",
        "Died: " + str(ecosystem.trackers["p"].deaths),
        "Starvation: " + str(ecosystem.trackers["p"].starve),
        "Old age: " + str(ecosystem.trackers["p"].old),
        "",
        "Av. max lifespan: ",
        str(av_life_p) + " seconds",
        "Av. lifespan: ",
        str(av_deathDay_p) + " seconds",
        "Av. base speed: ",
        str(av_speed_p),
    ]
    y = 20

    right_x = SIM_X + SCREEN_WIDTH + 10
    for line in stats:
        text = font.render(line, True, WHITE)
        screen.blit(text, (right_x, y))
        y += font.get_linesize()

    pygame.draw.rect(screen, (GREY), reset_button)
    reset_label = font.render("Reset", True, BLACK)
    screen.blit(reset_label, (reset_button.x + 16, reset_button.y + 8))

    pygame.draw.rect(screen, (GREY), slow_button)
    slow_label = font.render("Slow", True, BLACK)
    screen.blit(slow_label, (slow_button.x + 5, slow_button.y + 5))
    pygame.draw.rect(screen, (GREY), normal_button)
    normal_label = font.render("Normal", True, BLACK)
    screen.blit(normal_label, (normal_button.x + 5, normal_button.y + 5))
    pygame.draw.rect(screen, (GREY), fast_button)
    fast_label = font.render("Fast", True, BLACK)
    screen.blit(fast_label, (fast_button.x + 5, fast_button.y + 5))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()