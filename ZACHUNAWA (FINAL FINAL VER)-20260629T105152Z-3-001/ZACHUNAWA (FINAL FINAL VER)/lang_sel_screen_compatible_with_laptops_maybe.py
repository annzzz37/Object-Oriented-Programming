import pygame
import os
import sys
from abc import ABC, abstractmethod

WIDTH, HEIGHT = 1200, 700
BASE_ASSET_PATH = os.path.dirname(__file__)

def get_asset_path(relative_path):
    return os.path.join(BASE_ASSET_PATH, relative_path)

# =========================
# MODEL SECTION (M)
# =========================
# (Data/state for language selection, if any)
# No complex models here, but selected_language is the main data.

# =========================
# VIEW SECTION (V)
# =========================
# (All rendering/UI classes and methods)

class UIElement(ABC):  # VIEW (V) #Abstraction
    def __init__(self, xpos, ypos):
        self._xpos = xpos  #Encapsulation
        self._ypos = ypos  #Encapsulation

    @abstractmethod
    def draw(self, surface, *args, **kwargs):  #Abstraction #Polymorphism
        pass

    @property
    def xpos(self):  #Encapsulation
        return self._xpos

    @xpos.setter
    def xpos(self, value):  #Encapsulation
        self._xpos = value

    @property
    def ypos(self):  #Encapsulation
        return self._ypos

    @ypos.setter
    def ypos(self, value):  #Encapsulation
        self._ypos = value

class Button(UIElement):  # VIEW (V) #Inheritance
    def __init__(self, xpos, ypos, text, font, surface, width=400, height=70, border_radius=6, normal_color=(215, 181, 70), hover_color=(190, 89, 135), click_color=(190, 35, 35)):
        super().__init__(xpos, ypos)  #Inheritance
        self._text = text  #Encapsulation
        self._clicked = False  #Encapsulation
        self._font = font  #Encapsulation
        self._surface = surface  #Encapsulation
        self._width = width  #Encapsulation
        self._height = height  #Encapsulation
        self._border_radius = border_radius  #Encapsulation
        self._normal_color = normal_color  #Encapsulation
        self._hover_color = hover_color  #Encapsulation
        self._click_color = click_color  #Encapsulation
        self._rect = pygame.Rect(self.xpos, self.ypos, self.width, self.height)  #Encapsulation

    @property
    def text(self):  #Encapsulation
        return self._text

    @property
    def clicked(self):  #Encapsulation
        return self._clicked

    @property
    def width(self):  #Encapsulation
        return self._width

    @property
    def height(self):  #Encapsulation
        return self._height

    def draw(self, mouse_pos, mouse_clicked):  # VIEW (V) #Polymorphism (overrides UIElement.draw)
        self._clicked = False
        current_color = self._normal_color
        if self._rect.collidepoint(mouse_pos):
            current_color = self._hover_color
            if mouse_clicked:
                current_color = self._click_color
                self._clicked = True
        
        pygame.draw.rect(self._surface, current_color, self._rect, border_radius=self._border_radius)
        pygame.draw.rect(self._surface, pygame.Color('white'), self._rect, 2, border_radius=self._border_radius)
        
        text_surface = self._font.render(self._text, True, pygame.Color('white'))
        text_pos = (self.xpos + (self._width - text_surface.get_width()) // 2, self.ypos + (self._height - text_surface.get_height()) // 2)
        self._surface.blit(text_surface, text_pos)
        return self._clicked

class Image(UIElement):  # VIEW (V) #Inheritance
    def __init__(self, img_path, width, height, xpos, ypos):
        super().__init__(xpos, ypos)  #Inheritance
        try:
            self._image = pygame.image.load(get_asset_path(img_path)).convert_alpha()  #Encapsulation
            self._image = pygame.transform.scale(self._image, (width, height))  #Encapsulation
        except pygame.error:
            self._image = pygame.Surface((width, height), pygame.SRCALPHA)  #Encapsulation
            self._image.fill((100, 0, 0, 150))
            error_font = pygame.font.SysFont("Arial", 30)
            error_text = error_font.render("MISSING IMG!", True, (255, 255, 255))
            self._image.blit(error_text, error_text.get_rect(center=(width // 2, height // 2)))

    def draw(self, surface):  # VIEW (V) #Polymorphism (overrides UIElement.draw)
        surface.blit(self._image, (self.xpos, self.ypos))

# =========================
# CONTROLLER SECTION (C)
# =========================
# (Handles input, updates model, coordinates view)

def show_language_selection(screen):  # CONTROLLER (C)
    clock = pygame.time.Clock()  #Encapsulation
    
    try:
        title_font = pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/BBTMartiresFree-ExtraBold.ttf'), 70)  #Encapsulation
        button_font = pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/Square.ttf'), 40)  #Encapsulation
    except pygame.error:
        title_font = pygame.font.SysFont("Arial", 70)  #Encapsulation
        button_font = pygame.font.SysFont("Arial", 40)  #Encapsulation

    try:
        background = Image('Bakunawa Assets/Pictures/bakunawa_landscape.png', WIDTH, HEIGHT, 0, 0)  #Encapsulation
    except pygame.error:
        background = None

    languages = ["Filipino", "Cebuano", "English", "Hiligaynon", "Tagalog"]  #Encapsulation
    buttons = []  #Encapsulation
    
    start_y = HEIGHT // 2 - (len(languages) * 80) // 2  #Encapsulation
    for i, lang in enumerate(languages):
        button_x = (WIDTH - 400) // 2
        button_y = start_y + i * 85
        buttons.append(Button(button_x, button_y, lang.upper(), button_font, screen))

    selected_language = None  #Encapsulation

    running = True  #Encapsulation
    while running:
        mouse_clicked_this_frame = False  #Encapsulation
        mouse_pos = pygame.mouse.get_pos()  #Encapsulation

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_clicked_this_frame = True

        if background:
            background.draw(screen)
        else:
            screen.fill((45, 89, 135))

        title_surface = title_font.render("PUMILI NG WIKA", True, pygame.Color('white'))
        title_rect = title_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2 - (len(languages) * 80) // 2 - 80))
        screen.blit(title_surface, title_rect)

        for button in buttons:
            if button.draw(mouse_pos, mouse_clicked_this_frame):
                selected_language = button.text.capitalize()
                running = False

        pygame.display.flip()
        clock.tick(60)

    return selected_language

if __name__ == '__main__':
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Bakunawa: Language Selection")
    
    chosen_lang = show_language_selection(screen)
    print(f"Selected Language: {chosen_lang}")
    pygame.quit()
    sys.exit()