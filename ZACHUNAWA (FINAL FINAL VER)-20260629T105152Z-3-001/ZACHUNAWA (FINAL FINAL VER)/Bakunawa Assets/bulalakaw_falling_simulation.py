import pygame, sys, os



class Bulalakaw(pygame.sprite.Sprite):
    def __init__(self, pos_x, pos_y):
        super().__init__()
        self.sprites = []
        self.is_animating = True
        def get_asset_path(rel_path):
            base_path = os.path.dirname(__file__)
            return os.path.join(base_path, rel_path)
        self.sprites.append(pygame.image.load(get_asset_path('Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_1.png')))
        self.sprites.append(pygame.image.load(get_asset_path('Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_2.png')))
        self.sprites.append(pygame.image.load(get_asset_path('Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_3.png')))
        self.sprites.append(pygame.image.load(get_asset_path('Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_4.png')))
        self.sprites.append(pygame.image.load(get_asset_path('Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_5.png')))
        self.sprites.append(pygame.image.load(get_asset_path('Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_6.png')))
        self.current_sprite = 0
        self.image = self.sprites[self.current_sprite]
        
        self.rect = self.image.get_rect()
        self.rect.topleft = [pos_x, pos_y]
   
   
    def update(self, speed):
        self.current_sprite += speed
        
        if self.current_sprite >= len(self.sprites):
                self.current_sprite = 0
                
        self.image = self.sprites[int(self.current_sprite)]
                


pygame.init()
clock = pygame.time.Clock()

width = 1000
height = 600
screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Bulalakaw Simulation")


moving = pygame.sprite.Group()
bulalakaw = Bulalakaw(100, 100)
moving.add(bulalakaw)

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            bulalakaw.animate()
            

    screen.fill((0,0,0,))
    moving.draw(screen)
    moving.update(0.15)
    pygame.display.flip()
    clock.tick(60)