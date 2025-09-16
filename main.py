import os
import pygame
import sys
import random
from collision import collision_array
from checkpoint import checkpoint_array

pygame.init()

SCREEN_WIDTH, SCREEN_HEIGHT = 600, 500

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Simple Drawing App")

MAP_WIDTH, MAP_HEIGHT = 1440, 1120
map_img=pygame.image.load("map.png").convert()
map_img = pygame.transform.scale(map_img, (MAP_WIDTH, MAP_HEIGHT))
map_img1=pygame.image.load("map1.png").convert_alpha()
map_img1 = pygame.transform.scale(map_img1, (MAP_WIDTH, MAP_HEIGHT))


TILE_SIZE = 16

TILES_X=MAP_WIDTH // TILE_SIZE
TILES_Y=MAP_HEIGHT // TILE_SIZE

player_size=32
player_rect=pygame.Rect(249,299,player_size,player_size)

offset_x=0
offset_y=0

speed=4


def load_images(folder):
    images=[]
    for i in range(0,4):
        img_path=os.path.join(folder,f"{i}.png")
        img=pygame.image.load(img_path).convert_alpha()
        img=pygame.transform.scale(img,(player_size,player_size))
        images.append(img)
    return images

player_animations={
    "down":load_images("player/down"),
    "up":load_images("player/up"),
    "left":load_images("player/left"),
    "right":load_images("player/right"),
}

current_animation="down"
frame_index=0
frame_timer=0
frame_duration=10

def load_chick_images():
    images=[]
    for i in range(0,3):
        img_path=os.path.join("chicks","idle","left",f"{i}.png")
        img=pygame.image.load(img_path).convert_alpha()
        img=pygame.transform.scale(img,(16,16))
        images.append(img)
    return images

chick_images=load_chick_images()
chick_frame_index=0
chick_frame_timer=0
chick_frame_delay=30

chickens=[]
available_tiles = []
for row_index, row in enumerate(checkpoint_array):
    for col_index, value in enumerate(row):
        if value != -1:
            available_tiles.append((col_index, row_index))

random_tiles = [(600,200),(1100,200),(600,800),(1100,800)]
for (col, row) in random_tiles:
    chick_rect = pygame.Rect(col, row , 24, 24)
    chickens.append(chick_rect)

def can_move(new_offset_x, new_offset_y):
    map_x = -(new_offset_x) + player_rect.centerx
    map_y = -(new_offset_y) + player_rect.centery

    tile_x = map_x // TILE_SIZE
    tile_y = map_y // TILE_SIZE

    if not (0 <= tile_x < TILES_X and 0 <= tile_y < TILES_Y):
        return False
    if collision_array[tile_y][tile_x] == 35:
        return False

    # check chicken collision
    test_rect = player_rect
    for chick in chickens:
        chick_screen_rect = pygame.Rect(
            chick.x + new_offset_x,
            chick.y + new_offset_y,
            chick.width,
            chick.height
        )
        if test_rect.colliderect(chick_screen_rect):
            return False

    return True


def clamp_offset(x,y):
    max_offset_x=0
    max_offset_y=0
    min_offset_x=-(MAP_WIDTH-SCREEN_WIDTH)
    min_offset_y=-(MAP_HEIGHT-SCREEN_HEIGHT)
    
    x=max(min_offset_x,min(max_offset_x,x))
    y=max(min_offset_y,min(max_offset_y,y))

    return x,y


clock=pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False

        
    keys=pygame.key.get_pressed()
    new_offset_x=offset_x
    new_offset_y=offset_y
    moving=False

   
    if keys[pygame.K_LEFT]:
        new_offset_x += speed
        current_animation="left"
        moving=True
    if keys[pygame.K_RIGHT]:
        new_offset_x -= speed
        current_animation="right"
        moving=True 
    if keys[pygame.K_UP]:
        new_offset_y += speed
        current_animation="up"
        moving=True
    if keys[pygame.K_DOWN]:
        new_offset_y -= speed
        current_animation="down"
        moving=True

    # Handle space key for pushing chickens
    if keys[pygame.K_SPACE]:
        # Calculate player's world position
        player_world_x = player_rect.centerx - offset_x
        player_world_y = player_rect.centery - offset_y
        
        for chick in chickens:
            # Calculate distance between player and chicken centers
            chick_center_x = chick.centerx
            chick_center_y = chick.centery
            
            dx = chick_center_x - player_world_x
            dy = chick_center_y - player_world_y
            distance = (dx**2 + dy**2)**0.5
            
            # If chicken is within pushing range (e.g., 40 pixels)
            if distance <= 40:
                # Push chicken away from player
                if abs(dx) > abs(dy):
                    if dx > 0:
                        chick.x += 20
                    else:
                        chick.x -= 20
                else:
                    if dy > 0:
                        chick.y += 20
                    else:
                        chick.y -= 20
                        
                # Keep chicken within map boundaries
                chick.x = max(0, min(MAP_WIDTH - chick.width, chick.x))
                chick.y = max(0, min(MAP_HEIGHT - chick.height, chick.y))

    new_offset_x, new_offset_y=clamp_offset(new_offset_x,new_offset_y)

    if can_move(new_offset_x, new_offset_y):
        offset_x = new_offset_x
        offset_y = new_offset_y

    if moving:
        frame_timer += 1
        if frame_timer >= frame_duration:
            frame_timer = 0
            frame_index = (frame_index + 1) % len(player_animations[current_animation])
    else:
        frame_index = 0
        frame_timer = 0

    player_img=player_animations[current_animation][frame_index]


    chick_frame_timer += 1
    if chick_frame_timer >= chick_frame_delay:
        chick_frame_timer = 0
        chick_frame_index = (chick_frame_index + 1) % len(chick_images)
    
    chick_img=chick_images[chick_frame_index]


    screen.fill((0, 0, 0))
    screen.blit(map_img, (offset_x, offset_y))

    for chick_rect in chickens:
        screen.blit(chick_img, (chick_rect.x+offset_x, chick_rect.y+offset_y))

    screen.blit(player_img, player_rect.topleft)
    screen.blit(map_img1, (offset_x, offset_y))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()