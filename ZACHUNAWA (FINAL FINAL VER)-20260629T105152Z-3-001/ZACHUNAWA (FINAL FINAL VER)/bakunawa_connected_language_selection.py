import pygame
import random
import copy
import json
import unicodedata
import sys
import os
import math
import lang_sel_screen_compatible_with_laptops_maybe as lang_sel_screen
from abc import ABC, abstractmethod # Import ABC and abstractmethod

pygame.init()
pygame.key.start_text_input()

WIDTH, HEIGHT = 1200, 700
FPS = 60
LIVES_START = 7
WIKA_DISPLAY_NAMES = { # Mapping actual language names to the WIKA list index if needed for display
    "Filipino": "Filipino", # Assuming Filipino is in WIKA[2] or similar
    "Cebuano": "Cebuano",   # Assuming Cebuano is in WIKA[0] or similar
    "English": "English",
    "Hiligaynon": "Hiligaynon",
    "Tagalog": "Tagalog"
}
# To match the WIKA list in your original code:
# WIKA = ["Cebuano", "Ilocano", "Filipino", "Hiligaynon", "Tagalog"]
# We'll use the selected_language directly for display now.


BASE_ASSET_PATH = os.path.dirname(__file__)

def get_asset_path(relative_path):
    if relative_path.lstrip('/').startswith('/'):
        relative_path = relative_path.lstrip('/')
    return os.path.join(BASE_ASSET_PATH, relative_path)

def remove_accents(text):
    return ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )

# New: Map languages to their respective word list JSON files
# Note: English language currently uses Ilocano words since no English word file exists
LANGUAGE_WORD_FILES = {
    "Filipino": 'Bakunawa Assets/Words/clean_filipino_word_list.json',
    "Cebuano": 'Bakunawa Assets/Words/clean_cebuano_word_list.json',
    "English": 'Bakunawa Assets/Words/clean_ilocano_word_list.json',  # Using Ilocano words for English
    "Hiligaynon": 'Bakunawa Assets/Words/clean_hiligaynon_word_list.json',
    "Tagalog": 'Bakunawa Assets/Words/clean_tagalog_word_list.json',
}

# These global word lists will now be populated based on language selection
madali_words = []
katamtaman_words = []
mahirap_words = []

PALETTE = {
    "teal1": (33, 140, 144),
    "soft_yellow": (215, 181, 70),
    "soft_red": (180, 60, 60),
}

# =========================
# MODEL SECTION (M)
# =========================
# (Game state, word lists, data classes)
# - GameState, Game, Word, Bulalakaw, SoundWaveProjectile, LivesIndicator, etc.

# Abstract Base Class for Game States
class GameState(ABC):  # MODEL (M) - Abstract base for game state logic #Abstraction
    def __init__(self, screen):
        self._screen = screen  #Encapsulation

    @abstractmethod
    def handle_event(self, event):  # CONTROLLER (C) #Abstraction #Polymorphism
        pass

    @abstractmethod
    def update(self, delta_time):  # CONTROLLER (C) #Abstraction #Polymorphism
        pass

    @abstractmethod
    def draw(self, mouse_pos, mouse_clicked):  # VIEW (V) #Abstraction #Polymorphism
        pass

class Bulalakaw(pygame.sprite.Sprite):  # MODEL (M) - Represents a falling/booming object #Inheritance
    def __init__(self, pos_x, pos_y, asset_paths):
        super().__init__()  #Inheritance
        self._sprites = []  #Encapsulation
        self._booming = False  #Encapsulation
        for i in range(1, 7):
            img = pygame.image.load(get_asset_path(asset_paths['falling'].format(i))).convert_alpha()
            self._sprites.append(img)
        for i in range(1, 7):
            img = pygame.image.load(get_asset_path(asset_paths['boom'].format(i))).convert_alpha()
            self._sprites.append(img)

        self._current_sprite = 0  #Encapsulation
        self.image = self._sprites[self._current_sprite]  #Encapsulation
        self.rect = self.image.get_rect(topleft=(pos_x, pos_y))  #Encapsulation
        self._animation_speed = 10.0  #Encapsulation
        self._animation_timer = 0.0  #Encapsulation

    @property
    def booming(self):  #MODEL (M) #Encapsulation
        return self._booming

    def boom(self):  #MODEL (M) #Encapsulation
        self._booming = True
        self._current_sprite = 6
        self._animation_timer = 0

    def update(self, delta_time):  #MODEL (M) #Polymorphism (overrides Sprite.update)
        self._animation_timer += self._animation_speed * delta_time
        if not self._booming:
            if self._animation_timer >= 6:
                self._animation_timer = 0
            self._current_sprite = int(self._animation_timer) % 6
        else:
            target_sprite_index = 6 + int(self._animation_timer)
            if target_sprite_index >= 12:
                self._current_sprite = 11
                return True
            else:
                self._current_sprite = target_sprite_index

        self.image = self._sprites[self._current_sprite]
        return False

class SoundWaveProjectile:  # MODEL (M) - Represents a projectile
    def __init__(self, xpos, ypos, target_x, target_y, speed=25, base_radius=30, thickness=4, color=(255, 255, 255)):
        self._x = float(xpos)  #Encapsulation
        self._y = float(ypos)  #Encapsulation
        self._target_x = target_x  #Encapsulation
        self._target_y = target_y  #Encapsulation
        self._speed = speed  #Encapsulation
        self._base_radius = base_radius  #Encapsulation
        self._thickness = thickness  #Encapsulation
        self._color = color  #Encapsulation
        
        self._dx = self._target_x - self._x # Encapsulated
        self._dy = self._target_y - self._y # Encapsulated
        dist = (self._dx**2 + self._dy**2)**0.5
        if dist != 0:
            self._dx /= dist
            self._dy /= dist
        else:
            self._dx, self._dy = 0, -1
        
        self._done = False  #Encapsulation

        self._animation_timer = 0.0  #Encapsulation
        self._animation_speed = 30.0  #Encapsulation
        self._fluctuation_magnitude = 5  #Encapsulation

        self._current_radius = self._base_radius  #Encapsulation
        self.rect = pygame.Rect(0, 0, self._current_radius * 2, self._current_radius * 2)  #Encapsulation
        self.rect.center = (int(self._x), int(self._y))  #Encapsulation

    @property
    def done(self):  #Encapsulation
        return self._done

    @done.setter
    def done(self, value):  #Encapsulation
        self._done = value

    @property
    def x(self):  #Encapsulation
        return self._x

    @property
    def y(self):  #Encapsulation
        return self._y

    @property
    def current_radius(self):  #Encapsulation
        return self._current_radius

    @property
    def thickness(self):  #Encapsulation
        return self._thickness

    @property
    def color(self):  #Encapsulation
        return self._color

    def update(self, delta_time):  #MODEL (M)
        self._x += self._dx * self._speed * delta_time
        self._y += self._dy * self._speed * delta_time

        self._animation_timer += self._animation_speed * delta_time
        self._current_radius = self._base_radius + self._fluctuation_magnitude * math.sin(self._animation_timer)
        self._current_radius = max(self._thickness, int(self._current_radius))
        
        old_center = self.rect.center
        self.rect.width = self.rect.height = self._current_radius * 2
        self.rect.center = old_center
        self.rect.center = (int(self._x), int(self._y))

        target_reached_x = (self._dx > 0 and self._x >= self._target_x) or \
                           (self._dx < 0 and self._x <= self._target_x) or \
                           self._dx == 0
        
        target_reached_y = (self._dy > 0 and self._y >= self._target_y) or \
                           (self._dy < 0 and self._y <= self._target_y) or \
                           self._dy == 0
        
        if (target_reached_x and target_reached_y) or not pygame.display.get_surface().get_rect().colliderect(self.rect):
            self._done = True


    def draw(self, surface):  # VIEW (V)
        if self._done or self._current_radius <= 0:
            return

        draw_color = self._color 
        
        try:
            pygame.draw.circle(surface, draw_color, 
                               (int(self._x), int(self._y)), 
                               int(self._current_radius), 
                               self._thickness)
        except ValueError as e:
            pass

class Word:  # MODEL (M) - Represents a word object in the game
    def __init__(self, text, speed, xpos, ypos, fonts, bulalakaw_asset_paths):
        self._text = text  #Encapsulation
        self._speed = speed  #Encapsulation
        self._typed = False  #Encapsulation
        self._hit_by_projectile = False  #Encapsulation
        self._boom_animation_finished = False  #Encapsulation
        self._fonts = fonts  #Encapsulation

        self.bulalakaw = Bulalakaw(xpos, ypos, bulalakaw_asset_paths)
        self.rect = self.bulalakaw.rect.copy()

        # Calculate text positioning with better handling for longer words
        text_surface = self._fonts['word'].render(self._text.upper(), True, pygame.Color('white'))
        text_width = text_surface.get_width()
        meteorite_width = self.rect.width
        
        # For longer words, adjust positioning to ensure text fits
        if text_width > meteorite_width:
            # If text is longer than meteorite, center it but allow overflow
            self._text_offset_x = (meteorite_width - text_width) // 2
        else:
            # Normal centering for shorter words
            self._text_offset_x = (meteorite_width - text_width) // 2
            
        self._text_offset_y = (self.rect.height - text_surface.get_height()) // 2 + 20 # Encapsulated

    @property
    def text(self):  #Encapsulation
        return self._text

    @property
    def typed(self):  #Encapsulation
        return self._typed

    @property
    def hit_by_projectile(self):  #Encapsulation
        return self._hit_by_projectile

    @property
    def speed(self):  #Encapsulation
        return self._speed

    def draw(self, surface, active_string):  # VIEW (V) #Polymorphism (could be overridden)
        surface.blit(self.bulalakaw.image, self.bulalakaw.rect)

        normalized_word = remove_accents(self._text.lower())
        normalized_input = remove_accents(active_string.lower())

        match_prefix = normalized_word.startswith(normalized_input) if normalized_input else False

        x = self.bulalakaw.rect.x + self._text_offset_x
        y = self.bulalakaw.rect.y + self._text_offset_y

        for i, char in enumerate(self._text.upper()):
            color = pygame.Color('green') if match_prefix and i < len(active_string) else pygame.Color('white')
            char_surface = self._fonts['word'].render(char, True, color)
            surface.blit(char_surface, (x, y))
            x += char_surface.get_width()

    def update(self, delta_time):  #MODEL (M) #Polymorphism (could be overridden)
        if not self.bulalakaw.booming:
            self.bulalakaw.rect.y += self._speed
            self.rect = self.bulalakaw.rect.copy()

        if self.bulalakaw.update(delta_time):
            if self.bulalakaw.booming:
                self._boom_animation_finished = True
        
        if (self._hit_by_projectile and self._boom_animation_finished) or \
           (not self._typed and self.get_bottom() > HEIGHT):
            return True

        return False

    def trigger_typed(self):  #Encapsulation
        self._typed = True

    def trigger_boom_from_hit(self):  #Encapsulation
        if not self._hit_by_projectile:
            self._hit_by_projectile = True
            self.bulalakaw.boom()

    def get_bottom(self):  #Encapsulation
        return self.bulalakaw.rect.bottom

class Button:  # VIEW (V) - UI button
    def __init__(self, xpos, ypos, text, font, surface, width=35, height=35):
        self._xpos = xpos  #Encapsulation
        self._ypos = ypos  #Encapsulation
        self._text = text  #Encapsulation
        self._clicked = False  #Encapsulation
        self._font = font  #Encapsulation
        self._surface = surface  #Encapsulation
        self.rect = None
        self._width = width  #Encapsulation
        self._height = height  #Encapsulation

    @property
    def clicked(self):  #Encapsulation
        return self._clicked

    def draw_circle_button(self, mouse_pos, mouse_clicked):  # VIEW (V) #Polymorphism (could be overridden)
        self._clicked = False
        circle = pygame.draw.circle(self._surface, (45, 89, 135), (self._xpos, self._ypos), 35)
        if circle.collidepoint(mouse_pos):
            if mouse_clicked:
                pygame.draw.circle(self._surface, (190, 35, 35), (self._xpos, self._ypos), 35)
                self._clicked = True
            else:
                pygame.draw.circle(self._surface, (190, 89, 135), (self._xpos, self._ypos), 35)
        pygame.draw.circle(self._surface, pygame.Color('white'), (self._xpos, self._ypos), 35, 3)
        text_surface = self._font.render(self._text, True, pygame.Color('white'))
        self._surface.blit(text_surface, (self._xpos - text_surface.get_width() // 2, self._ypos - text_surface.get_height() // 2))
        self.rect = circle
        return self._clicked

    def draw_rect_button(self, mouse_pos, mouse_clicked):  # VIEW (V) #Polymorphism (could be overridden)
        self._clicked = False
        rect = pygame.Rect(self._xpos, self._ypos, self._width, self._height)
        pygame.draw.rect(self._surface, PALETTE["soft_yellow"], rect, border_radius=6)
        if rect.collidepoint(mouse_pos):
            if mouse_clicked:
                pygame.draw.rect(self._surface, (190, 35, 35), rect, border_radius=3)
                self._clicked = True
            else:
                pygame.draw.rect(self._surface, (190, 89, 135), rect, border_radius=3)
        pygame.draw.rect(self._surface, pygame.Color('white'), rect, 2, border_radius=6)
        text_surface = self._font.render(self._text, True, pygame.Color('white'))
        text_pos = (self._xpos + (self._width - text_surface.get_width()) // 2, self._ypos + (self._height - text_surface.get_height()) // 2)
        self._surface.blit(text_surface, text_pos)
        self.rect = rect
        return self._clicked

class Image:  # VIEW (V) - For drawing images
    def __init__(self, img, width, height, xpos, ypos):
        self._image = pygame.transform.scale(img, (width, height))  #Encapsulation
        self._xpos = xpos  #Encapsulation
        self._ypos = ypos  #Encapsulation

    def draw(self, surface):  # VIEW (V)
        surface.blit(self._image, (self._xpos, self._ypos))

class LivesIndicator:  # VIEW (V) - For drawing lives
    def __init__(self, image_paths, xpos, ypos, width, height, max_lives=7):
        self._images = []  #Encapsulation
        for path in image_paths:
            img = pygame.image.load(get_asset_path(path)).convert_alpha()
            img = pygame.transform.scale(img, (width, height))
            self._images.append(img)
        self._xpos = xpos  #Encapsulation
        self._ypos = ypos  #Encapsulation
        self._max_lives = max_lives  #Encapsulation

    def draw(self, surface, lives_remaining):  # VIEW (V)
        index = self._max_lives - lives_remaining
        index = max(0, min(index, len(self._images) - 1))
        surface.blit(self._images[index], (self._xpos, self._ypos))

class Game(GameState):  # MODEL (M) + CONTROLLER (C) + VIEW (V) #Inheritance
    def __init__(self, screen, selected_language):
        super().__init__(screen)  #Inheritance
        pygame.display.set_caption("Bakunawa: Typing Game")
        self.clock = pygame.time.Clock()  #Encapsulation
        
        self._game_over = False  #Encapsulation

        self._selected_language = selected_language  #Encapsulation
        self._load_word_lists_for_language(selected_language)

        self._assets = self.load_assets()  #Encapsulation
        self._bg = Image(self._assets['bg_img'], WIDTH, HEIGHT, 0, 0)  #Encapsulation
        self._fonts = self._assets['fonts']  #Encapsulation
        
        self._gong_sfx = self._assets['gong_sfx']  #Encapsulation
        self._wrong_sfx = self._assets['wrong_sfx']  #Encapsulation
        self._explosion_sfx = self._assets['explosion_sfx']  #Encapsulation

        self._lives = LIVES_START  #Encapsulation
        self._level = 1  #Encapsulation
        self._score = 0  #Encapsulation
        self._active_string = ''  #Encapsulation
        self._submit = ''  #Encapsulation
        self._paused = False  #Encapsulation
        self._new_level = True  #Encapsulation
        self._word_objects = []  #Encapsulation
        self._words_generated_this_level = 0  #Encapsulation
        self._words_typed_this_level = 0  #Encapsulation
        self._words_missed_this_level = 0  #Encapsulation

        self._actor_current_frame = 0  #Encapsulation
        self._actor_animation_timer = 0.0  #Encapsulation
        self._actor_is_animating = False  #Encapsulation
        self._actor_animation_speed = 10.0  #Encapsulation
        
        # Load abatang frames and ensure they are handled internally
        self._abatang_frames = []
        self._load_abatang_frames()  # Call this after assets are loaded, but before duration is calculated
        self._actor_animation_duration_frames = len(self._abatang_frames)


        self._actor_idle_image = pygame.image.load(get_asset_path('Bakunawa Assets/Pictures/Sprites/Tao/abatang1.png')).convert_alpha()
        self._actor_idle_image = pygame.transform.scale(self._actor_idle_image, (160, 160))
        self._current_actor_image = self._actor_idle_image  #Encapsulation
        self._actor_pos_x = 69  #Encapsulation
        self._actor_pos_y = 509  #Encapsulation

        self._projectile_pending_target = None  #Encapsulation

        moon_lives_paths = [
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_1.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_2.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_3.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_4.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_5.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_6.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_7.png',
            'Bakunawa Assets/Pictures/Sprites/Moon/Buwan_8.png'
        ]

        self._lives_indicator = LivesIndicator(  #Encapsulation
            image_paths=moon_lives_paths,
            xpos=819,
            ypos=540,
            width=160,
            height=160,
            max_lives=7
        )

        self._bulalakaw_assets = {  #Encapsulation
            "falling": 'Bakunawa Assets/Pictures/Sprites/Bulalakaw/Falling/Bulalakaw_{}.png',
            "boom": 'Bakunawa Assets/Pictures/Sprites/Bulalakaw/Boom/Sabog_{}.png'
        }
        
        self._projectiles = []  #Encapsulation

        self._choices = [True, False, False]  #Encapsulation
        self._last_choices_before_pause = copy.deepcopy(self._choices)  #Encapsulation

        # NEW: Bakunawa head animation variables
        self._bakunawa_frames = []
        self._load_bakunawa_frames()
        self._bakunawa_current_frame = 0
        self._bakunawa_animation_timer = 0.0
        self._bakunawa_animation_speed = 7.0 # Adjust speed as needed
        self._current_bakunawa_image = None
        self._bakunawa_pos_x = WIDTH - 610 # Adjust position as needed
        self._bakunawa_pos_y = -220 # Adjust position as needed

    # Properties to expose controlled access to game state
    @property
    def game_over(self):  #Encapsulation
        return self._game_over

    @property
    def paused(self):  #Encapsulation
        return self._paused

    @property
    def lives(self):  #Encapsulation
        return self._lives

    @property
    def score(self):  #Encapsulation
        return self._score

    @property
    def selected_language(self):  #Encapsulation
        return self._selected_language

    def _load_word_lists_for_language(self, lang_name):  #MODEL (M)
        global madali_words, katamtaman_words, mahirap_words
        
        word_file_path = LANGUAGE_WORD_FILES.get(lang_name, LANGUAGE_WORD_FILES["Cebuano"])
        
        try:
            full_path = get_asset_path(word_file_path)
            if not os.path.exists(full_path):
                print(f"Error: Word list file not found for {lang_name} at {full_path}. Defaulting to Cebuano.")
                word_file_path = LANGUAGE_WORD_FILES["Cebuano"]
                full_path = get_asset_path(word_file_path)

            with open(full_path, 'r', encoding='utf-8') as mga_salita:
                all_words = json.load(mga_salita)
                
            madali_words.clear()
            katamtaman_words.clear()
            mahirap_words.clear()

            for word in all_words:
                wl = len(word)
                if 4 <= wl <= 6:
                    madali_words.append(word)
                elif 7 <= wl <= 12:
                    katamtaman_words.append(word)
                elif 13 <= wl <= 18:
                    mahirap_words.append(word)
            
            print(f"Successfully loaded {len(all_words)} words for {lang_name}.")
            print(f"  - Madali (4-6 chars): {len(madali_words)} words")
            print(f"  - Katamtaman (7-12 chars): {len(katamtaman_words)} words")
            print(f"  - Mahirap (13-18 chars): {len(mahirap_words)} words")

        except Exception as e:
            print(f"Error loading word list for {lang_name}: {e}. Ensuring word lists are empty.")
            madali_words.clear()
            katamtaman_words.clear()
            mahirap_words.clear()

    def _load_abatang_frames(self):  #MODEL (M)
        for i in range(1, 5):
            path = get_asset_path(f'Bakunawa Assets/Pictures/Sprites/Tao/abatang{i}.png')
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, (160, 160))
                self._abatang_frames.append(img)
            except pygame.error as e:
                print(f"Warning: Could not load abatang frame {path}: {e}")
                if not self._abatang_frames:
                    placeholder_path = get_asset_path('Bakunawa Assets/Pictures/Sprites/Tao/abatang1.png')
                    try:
                        placeholder_img = pygame.image.load(placeholder_path).convert_alpha()
                        placeholder_img = pygame.transform.scale(placeholder_img, (160, 160))
                        self._abatang_frames.append(placeholder_img)
                    except pygame.error as ee:
                        print(f"CRITICAL ERROR: Could not load even the fallback actor image: {ee}")
                        self._abatang_frames.append(pygame.Surface((160,160), pygame.SRCALPHA))
                        self._abatang_frames[0].fill((0,0,0,255))
                else:
                    self._abatang_frames.append(self._abatang_frames[-1])

    def _load_bakunawa_frames(self):  #MODEL (M)
        for i in range(1, 8): # bakunawa_1.png to bakunawa_7.png
            path = get_asset_path(f'Bakunawa Assets/Pictures/Sprites/Bakunawa/bakunawa_{i}.png')
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, (900, 900)) # Adjust size as needed
                self._bakunawa_frames.append(img)
            except pygame.error as e:
                print(f"Warning: Could not load Bakunawa frame {path}: {e}")
                if not self._bakunawa_frames:
                    # Fallback if no images load
                    placeholder_path = get_asset_path('Bakunawa Assets/Pictures/Sprites/Bakunawa/bakunawa_1.png')
                    try:
                        placeholder_img = pygame.image.load(placeholder_path).convert_alpha()
                        placeholder_img = pygame.transform.scale(placeholder_img, (300, 300))
                        self._bakunawa_frames.append(placeholder_img)
                    except pygame.error as ee:
                        print(f"CRITICAL ERROR: Could not load even the fallback Bakunawa image: {ee}")
                        self._bakunawa_frames.append(pygame.Surface((300,300), pygame.SRCALPHA))
                        self._bakunawa_frames[0].fill((0,0,0,0)) # Transparent placeholder
                else:
                    self._bakunawa_frames.append(self._bakunawa_frames[-1])
        if self._bakunawa_frames:
            self._current_bakunawa_image = self._bakunawa_frames[0]


    def load_assets(self):  #MODEL (M)
        assets = {}
        assets['bg_img'] = pygame.image.load(get_asset_path('Bakunawa Assets/Pictures/bakunawa_landscape.png')).convert()
        
        assets['moon_tanga'] = pygame.image.load(get_asset_path('Bakunawa Assets/Pictures/Sprites/Moon/moontanga.png')).convert_alpha()

        assets['fonts'] = {
            'karatula': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/LL KARATULA 020721.ttf'), 30),
            'karatula_65': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/LL KARATULA 020721.ttf'), 65),
            'karatula_25': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/LL KARATULA 020721.ttf'), 25),
            'karatula_45': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/LL KARATULA 020721.ttf'), 45),
            'square': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/Square.ttf'), 50),
            'kawit': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/KawitFree-CndItalic.ttf'), 85),
            'martiresExtraBold': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/BBTMartiresFree-ExtraBold.ttf'), 55),
            'pause': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/1up.ttf'), 38),
            'word': pygame.font.Font(get_asset_path('Bakunawa Assets/Fonts/GentiumPlus-Bold.ttf'), 38)
        }

        try:
            assets['gong_sfx'] = pygame.mixer.Sound(get_asset_path('Bakunawa Assets/Sounds/Sfx/sfx_gong.wav'))
            assets['gong_sfx'].set_volume(0.3)
        except pygame.error as e:
            print(f"Warning: Could not load gong sound effect: {e}")
            assets['gong_sfx'] = None
        
        try:
            assets['wrong_sfx'] = pygame.mixer.Sound(get_asset_path('Bakunawa Assets/Sounds/SFx/sfx_wrong.mp3'))
            assets['wrong_sfx'].set_volume(0.5)
        except pygame.error as e:
            print(f"Warning: Could not load wrong word sound effect: {e}")
            assets['wrong_sfx'] = None
            
        try:
            assets['explosion_sfx'] = pygame.mixer.Sound(get_asset_path('Bakunawa Assets/Sounds/SFx/sfx_explosion.wav'))
            assets['explosion_sfx'].set_volume(0.7)
        except pygame.error as e:
            print(f"Warning: Could not load explosion sound effect: {e}")
            assets['explosion_sfx'] = None

        return assets

    def _generate_level(self):  #MODEL (M)
        word_objs = []
        if self._choices[0]:
            wordlist = madali_words
            difficulty = "Madali"
        elif self._choices[1]:
            wordlist = katamtaman_words
            difficulty = "Katamtaman"
        elif self._choices[2]:
            wordlist = mahirap_words
            difficulty = "Mahirap"
        else:
            wordlist = madali_words
            difficulty = "Madali (default)"

        print(f"Generating level with difficulty: {difficulty}")
        print(f"Available words for {difficulty}: {len(wordlist)}")

        if not wordlist:
            print("Warning: Selected word list is empty. Cannot generate words.")
            return []

        sample_img = pygame.image.load(get_asset_path(self._bulalakaw_assets['falling'].format(1))).convert_alpha()
        meteorite_w, meteorite_h = sample_img.get_size()

        occupied_x = []
        words_needed = self._level
        attempts = 0
        max_attempts = 1000

        while len(word_objs) < words_needed and attempts < max_attempts:
            text = random.choice(wordlist).lower()
            text_surface = self._fonts['word'].render(text.upper(), True, (255, 255, 255))
            text_w = text_surface.get_width()

            left_pad = 50
            right_pad = 50
            min_spacing = 60
            max_x = WIDTH - meteorite_w - right_pad

            # Adjust text width constraint based on difficulty
            # For mahirap difficulty, allow longer words by using a more flexible constraint
            if difficulty == "Mahirap":
                # Allow text to be up to 1.5x the meteorite width for mahirap words
                max_text_width = int(meteorite_w * 1.5)
            else:
                # Original constraint for other difficulties
                max_text_width = meteorite_w - 10

            if max_x < left_pad or text_w > max_text_width:
                attempts += 1
                continue

            found_x = False
            inner_attempts = 0
            max_inner = 50

            while not found_x and inner_attempts < max_inner:
                xpos = random.randint(left_pad, max_x)

                overlap = False
                for (start_x, end_x) in occupied_x:
                    new_left = xpos - min_spacing
                    new_right = xpos + meteorite_w + min_spacing
                    exist_left = start_x - min_spacing
                    exist_right = end_x + min_spacing
                    if not (new_right < exist_left or new_left > exist_right):
                        overlap = True
                        break

                if not overlap:
                    found_x = True
                inner_attempts += 1

            if found_x:
                ypos = -meteorite_h - random.randint(10, 50)
                speed = random.randint(1, 2)
                new_word = Word(text, speed, xpos, ypos, self._fonts, self._bulalakaw_assets)
                word_objs.append(new_word)
                occupied_x.append((xpos, xpos + meteorite_w))
                attempts = 0
            else:
                attempts += 1

        if len(word_objs) < words_needed:
            print(f"Warning: only generated {len(word_objs)} words for level {self._level}")

        self._words_generated_this_level = len(word_objs)
        self._words_typed_this_level = 0
        self._words_missed_this_level = 0

        return word_objs

    def _check_answer(self):  #CONTROLLER (C)
        word_typed = None
        normalized_submit = remove_accents(self._submit.lower())
        for word in self._word_objects:
            if not word.typed:
                normalized_word = remove_accents(word.text.lower())
                if normalized_word == normalized_submit:
                    word_typed = word
                    break

        if word_typed:
            points = word_typed.speed * len(word_typed.text) * 10 * (len(word_typed.text) // 3)
            self._score += int(points)
            self._words_typed_this_level += 1
            word_typed.trigger_typed()

            self._actor_is_animating = True
            self._actor_current_frame = 0
            self._actor_animation_timer = 0.0
            
            self._projectile_pending_target = word_typed
            
        else:
            if self._wrong_sfx:
                self._wrong_sfx.play()

        self._submit = ''

    def draw(self, mouse_pos, mouse_clicked):  # VIEW (V) #Polymorphism (overrides GameState.draw)
        self._screen.fill((0, 0, 0))
        self._bg.draw(self._screen)
        
        self._lives_indicator.draw(self._screen, self._lives if self._lives >= 0 else 0)
        
        self._screen.blit(self._current_actor_image, (self._actor_pos_x, self._actor_pos_y))
        
        # NEW: Draw Bakunawa head
        if self._current_bakunawa_image:
            self._screen.blit(self._current_bakunawa_image, (self._bakunawa_pos_x, self._bakunawa_pos_y))

        pygame.draw.rect(self._screen, pygame.Color('white'), (250, 570, 550, 100), 1, border_radius=20)
        pygame.draw.rect(self._screen, pygame.Color('white'), (1000, 571, 170, 100), 1, border_radius=20)
        pygame.draw.rect(self._screen, pygame.Color('white'), (0, 0, WIDTH, HEIGHT), 3)
        pygame.draw.rect(self._screen, pygame.Color('black'), (0, 0, WIDTH, HEIGHT), 2)

        self._screen.blit(self._fonts['karatula_65'].render(f'{self._lives}', True, pygame.Color("white")), (1060, 605))
        self._screen.blit(self._fonts['karatula_25'].render(f'Buwan:', True, pygame.Color("white")), (1020, 577))
        self._screen.blit(self._fonts['karatula'].render(f'Wika: {self._selected_language}', True, pygame.Color('white')), (20, 20))
        self._screen.blit(self._fonts['karatula'].render(f'Antas: {self._level}', True, pygame.Color('white')), (20, 60))
        self._screen.blit(self._fonts['kawit'].render(self._active_string, True, pygame.Color('white')), (260, 582))
        self._screen.blit(self._fonts['karatula'].render(f'Puntos: {self._score}', True, pygame.Color('white')), (545, 35))

        self.pause_button = Button(1130, 60, 'II', self._fonts['pause'], self._screen)
        return self.pause_button.draw_circle_button(mouse_pos, mouse_clicked)

    def _draw_game_over(self, mouse_pos, mouse_clicked):  # VIEW (V)
        face = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        face.fill((0, 0, 0, 120))
        pygame.draw.rect(face, (*PALETTE['soft_red'], 150), [250, 120, 700, 490], 0, 5)
        pygame.draw.rect(face, (0,0,0,200), [250, 120, 700, 490], 5, 5)
        pygame.draw.rect(face, (0,0,0,250), [250, 160, 700, 80], 0, 5)
        
        phrase_text = 'NAUBOS NA ANG IYONG BUWAN!'
        phrase_surface = self._fonts['karatula_45'].render(phrase_text, True, pygame.Color(178, 34, 34))
        phrase_pos = (WIDTH // 2 - phrase_surface.get_width() // 2, 180)
        face.blit(phrase_surface, phrase_pos)

        score_label = f'Puntos: {self._score}'
        score_surface = self._fonts['karatula_45'].render(score_label, True, pygame.Color('white'))
        score_pos = (WIDTH // 2 - score_surface.get_width() // 2, 280)
        face.blit(score_surface, score_pos)

        continue_button = Button(310, 400, '>', self._fonts['pause'], face)
        exit_button = Button(710, 500, 'X', self._fonts['pause'], face)
        main_menu_button = Button(710, 400, '->', self._fonts['pause'], face)
        choose_button = Button(310, 500, 'W', self._fonts['pause'], face)
        
        con = "Maglaro ulit"
        con_face = self._fonts['karatula_45'].render(con, True, pygame.Color('white'))
        face.blit(con_face, (356, 377))
        pang = "Pangunahing"
        pang_face = self._fonts['karatula_25'].render(pang, True, pygame.Color('white'))
        pah = "Pahina"
        pah_face = self._fonts['karatula_25'].render(pah, True, pygame.Color('white'))
        face.blit(pah_face, (760, 400))
        face.blit(pang_face, (756, 370))
        cho = "Pumili ng Wika"
        cho_face = self._fonts['karatula_45'].render(cho, True, pygame.Color('white'))
        face.blit(cho_face, (356, 475))
        ex = 'Umalis'
        ex_face = self._fonts['karatula_45'].render(ex, True, pygame.Color('white'))
        face.blit(ex_face, (756, 475))

        clicked_choose = choose_button.draw_circle_button(mouse_pos, mouse_clicked)
        clicked_main_menu = main_menu_button.draw_circle_button(mouse_pos, mouse_clicked)
        clicked_continue = continue_button.draw_circle_button(mouse_pos, mouse_clicked)
        clicked_exit = exit_button.draw_circle_button(mouse_pos, mouse_clicked)

        self._screen.blit(face, (0, 0))

        # Return all four button states
        return clicked_continue, clicked_exit, clicked_choose, clicked_main_menu

    def _draw_pause(self, mouse_pos, mouse_clicked):  # VIEW (V)
        # Make overlay larger and more centered
        overlay_width, overlay_height = 900, 600
        overlay_x = (WIDTH - overlay_width) // 2
        overlay_y = (HEIGHT - overlay_height) // 2
        overlay = pygame.Surface((overlay_width, overlay_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        pygame.draw.rect(overlay, (0,0,0,220), [0, 0, overlay_width, overlay_height], 5, 10)

        # Title
        overlay.blit(self._fonts['karatula_45'].render('TALAKSAN', True, pygame.Color('white')), (overlay_width//2 - 120, 30))

        # ITULOY (upper left)
        ituloy_btn_x, ituloy_btn_y = 40, 40
        self.resume_button = Button(ituloy_btn_x, ituloy_btn_y, '>', self._fonts['pause'], overlay)
        resume_clicked = self.resume_button.draw_circle_button((mouse_pos[0]-overlay_x, mouse_pos[1]-overlay_y), mouse_clicked)
        ituloy_label = self._fonts['karatula_45'].render('ITULOY', True, pygame.Color('white'))
        overlay.blit(ituloy_label, (ituloy_btn_x + 60, ituloy_btn_y - 10))

        # UMALIS (upper right)
        umalis_btn_x, umalis_btn_y = overlay_width - 60, 40
        self.quit_button = Button(umalis_btn_x, umalis_btn_y, 'X', self._fonts['pause'], overlay)
        quit_clicked = self.quit_button.draw_circle_button((mouse_pos[0]-overlay_x, mouse_pos[1]-overlay_y), mouse_clicked)
        umalis_label = self._fonts['karatula_45'].render('UMALIS', True, pygame.Color('white'))
        overlay.blit(umalis_label, (umalis_btn_x - umalis_label.get_width() - 20, umalis_btn_y - 10))

        # ANTAS and difficulty buttons (centered vertically)
        antas_label = self._fonts['karatula_45'].render('ANTAS', True, pygame.Color('white'))
        overlay.blit(antas_label, (overlay_width//2 - antas_label.get_width()//2, 120))
        diff_start_y = 200
        diff_gap = 90
        madali_button = Button(overlay_width//2 - 200, diff_start_y, 'MADALI', self._fonts['square'], overlay, width=400, height=70)
        katamtaman_button = Button(overlay_width//2 - 200, diff_start_y + diff_gap, 'KATAMTAMAN', self._fonts['square'], overlay, width=400, height=70)
        mahirap_button = Button(overlay_width//2 - 200, diff_start_y + 2*diff_gap, 'MAHIRAP', self._fonts['square'], overlay, width=400, height=70)
        buttons = [madali_button, katamtaman_button, mahirap_button]
        for i, btn in enumerate(buttons):
            if btn.draw_rect_button((mouse_pos[0]-overlay_x, mouse_pos[1]-overlay_y), mouse_clicked):
                for j in range(len(self._choices)):
                    self._choices[j] = (i == j)
        button_rects = [
            (overlay_width//2 - 200, diff_start_y, 400, 70),
            (overlay_width//2 - 200, diff_start_y + diff_gap, 400, 70),
            (overlay_width//2 - 200, diff_start_y + 2*diff_gap, 400, 70)
        ]
        for i, selected in enumerate(self._choices):
            if selected:
                x, y, w, h = button_rects[i]
                pygame.draw.rect(overlay, pygame.Color('green'), (x, y, w, h), 6, border_radius=6)

        # PUMILI NG WIKA (lower left)
        choose_lang_btn_x, choose_lang_btn_y = 40, overlay_height - 100
        choose_lang_button = Button(choose_lang_btn_x, choose_lang_btn_y, 'W', self._fonts['pause'], overlay)
        choose_lang_clicked = choose_lang_button.draw_circle_button((mouse_pos[0]-overlay_x, mouse_pos[1]-overlay_y), mouse_clicked)
        cho = "Pumili ng Wika"
        cho_face = self._fonts['karatula_45'].render(cho, True, pygame.Color('white'))
        overlay.blit(cho_face, (choose_lang_btn_x + 60, choose_lang_btn_y - 10))

        # PANGUNAHING PAHINA (lower right)
        main_menu_btn_x, main_menu_btn_y = overlay_width - 60, overlay_height - 100
        main_menu_button = Button(main_menu_btn_x, main_menu_btn_y, '->', self._fonts['pause'], overlay)
        main_menu_clicked = main_menu_button.draw_circle_button((mouse_pos[0]-overlay_x, mouse_pos[1]-overlay_y), mouse_clicked)
        pang = "Pangunahing Pahina"
        pang_face = self._fonts['karatula_45'].render(pang, True, pygame.Color('white'))
        overlay.blit(pang_face, (main_menu_btn_x - pang_face.get_width() - 20, main_menu_btn_y - 10))

        self._screen.blit(overlay, (overlay_x, overlay_y))
        return resume_clicked, self._choices, quit_clicked, choose_lang_clicked, main_menu_clicked

    def handle_event(self, event):  # CONTROLLER (C) #Polymorphism (overrides GameState.handle_event)
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if not self._paused and not self._game_over:
            if event.type == pygame.TEXTINPUT:
                self._active_string += event.text
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    self._active_string = self._active_string[:-1]
                elif event.key == pygame.K_RETURN:
                    self._submit = self._active_string.lower()
                    self._active_string = ''
                    self._check_answer()
        
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            if self._paused:
                self._paused = False
                if self._choices != self._last_choices_before_pause:
                    self._level = 1
                    self._new_level = True
                    self._score = 0
                    self._lives = LIVES_START
                    self._word_objects = []
                    self._words_generated_this_level = 0
                    self._words_typed_this_level = 0
                    self._words_missed_this_level = 0
                self._last_choices_before_pause = copy.deepcopy(self._choices)
            else:
                self._paused = True
                self._last_choices_before_pause = copy.deepcopy(self._choices)

    def update(self, delta_time):  # CONTROLLER (C) #Polymorphism (overrides GameState.update)
        if self._paused or self._game_over:
            return

        if self._new_level:
            self._word_objects = self._generate_level()
            self._new_level = False

        if self._actor_is_animating:
            self._actor_animation_timer += self._actor_animation_speed * delta_time
            
            if self._actor_animation_timer >= self._actor_animation_duration_frames:
                if self._gong_sfx:
                    self._gong_sfx.play()

                self._actor_is_animating = False
                self._actor_current_frame = 0
                self._actor_animation_timer = 0.0
                self._current_actor_image = self._actor_idle_image

                if self._projectile_pending_target:
                    word_to_hit = self._projectile_pending_target
                    projectile_start_x = self._actor_pos_x + self._current_actor_image.get_width() // 2 + 30
                    projectile_start_y = self._actor_pos_y + self._current_actor_image.get_height() // 2 - 20
                    
                    projectile_target_x = word_to_hit.bulalakaw.rect.centerx
                    projectile_target_y = word_to_hit.bulalakaw.rect.centery
                    
                    new_projectile = SoundWaveProjectile(
                        projectile_start_x, 
                        projectile_start_y, 
                        projectile_target_x, 
                        projectile_target_y,
                        speed=1200, 
                        base_radius=20, 
                        thickness=4, 
                        color=(255, 255, 255)
                    ) 
                    self._projectiles.append(new_projectile)
                    self._projectile_pending_target = None 
            else:
                self._actor_current_frame = int(self._actor_animation_timer)
                self._actor_current_frame = min(self._actor_current_frame, self._actor_animation_duration_frames - 1)
                self._current_actor_image = self._abatang_frames[self._actor_current_frame]

        if self._bakunawa_frames:
            self._bakunawa_animation_timer += self._bakunawa_animation_speed * delta_time
            if self._bakunawa_animation_timer >= len(self._bakunawa_frames):
                self._bakunawa_animation_timer = 0
            self._bakunawa_current_frame = int(self._bakunawa_animation_timer)
            self._current_bakunawa_image = self._bakunawa_frames[self._bakunawa_current_frame]


        words_to_remove = []
        for word in self._word_objects:
            if word.update(delta_time): 
                if not word.hit_by_projectile and word.get_bottom() > HEIGHT:
                    self._lives -= 1
                    if not word.typed:
                        self._words_missed_this_level += 1
                words_to_remove.append(word)

        for word in words_to_remove:
            self._word_objects.remove(word)
        
        projectiles_to_remove = []
        for proj in self._projectiles:
            proj.update(delta_time)
            
            if proj.done: 
                projectiles_to_remove.append(proj)
                continue 

            for word in self._word_objects:
                if word.typed and not word.hit_by_projectile and proj.rect.colliderect(word.bulalakaw.rect):
                    word.trigger_boom_from_hit()
                    if self._explosion_sfx:
                        self._explosion_sfx.play()
                    proj.done = True 
                    break 

        for proj in projectiles_to_remove:
            if proj in self._projectiles:
                self._projectiles.remove(proj)

        if self._words_typed_this_level + self._words_missed_this_level >= self._words_generated_this_level and self._words_generated_this_level > 0:
            if len(self._word_objects) == 0 and len(self._projectiles) == 0:
                self._level += 1
                self._new_level = True

        if self._lives <= 0:
            self._game_over = True
            self._lives = 0 

    def main_loop(self):  # CONTROLLER (C)
        mouse_clicked_this_frame = False
        while True:
            delta_time = self.clock.tick(FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()
            mouse_clicked_this_frame = False

            for event in pygame.event.get():
                self.handle_event(event) # Delegate event handling to the abstract method
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_clicked_this_frame = True
            
            pause_button_clicked = self.draw(mouse_pos, mouse_clicked_this_frame) # Delegate drawing to abstract method

            if pause_button_clicked and not self._paused and not self._game_over:
                self._paused = True
                self._last_choices_before_pause = copy.deepcopy(self._choices)

            if self._paused:
                resume_clicked, _, quit_clicked, choose_lang_clicked, main_menu_clicked = self._draw_pause(mouse_pos, mouse_clicked_this_frame)
                if resume_clicked:
                    self._paused = False
                    if self._choices != self._last_choices_before_pause:
                        self._level = 1
                        self._new_level = True
                        self._score = 0
                        self._lives = LIVES_START
                        self._word_objects = []
                        self._words_generated_this_level = 0
                        self._words_typed_this_level = 0
                        self._words_missed_this_level = 0
                    self._last_choices_before_pause = copy.deepcopy(self._choices)
                if quit_clicked:
                    pygame.quit()
                    sys.exit()
                if choose_lang_clicked:
                    # Go to language selection and restart game
                    selected_language = lang_sel_screen.show_language_selection(self._screen)
                    if selected_language:
                        new_game = Game(self._screen, selected_language)
                        new_game.main_loop()
                    return
                if main_menu_clicked:
                    # Return to main menu (exit game loop)
                    return
            elif self._game_over:
                # Now handle all four buttons from game over screen
                continue_clicked, exit_clicked, choose_lang_clicked, main_menu_clicked = self._draw_game_over(mouse_pos, mouse_clicked_this_frame)
                if continue_clicked:
                    self._game_over = False
                    self._paused = True # Go back to paused state to allow difficulty selection
                    self._lives = LIVES_START
                    self._score = 0
                    self._word_objects = []
                    self._level = 1
                    self._new_level = True
                    self._active_string = ''
                    self._submit = ''
                    self._words_generated_this_level = 0
                    self._words_typed_this_level = 0
                    self._words_missed_this_level = 0
                    self._last_choices_before_pause = copy.deepcopy(self._choices)
                if exit_clicked:
                    pygame.quit()
                    sys.exit()
                if choose_lang_clicked:
                    # Go to language selection and restart game
                    selected_language = lang_sel_screen.show_language_selection(self._screen)
                    if selected_language:
                        new_game = Game(self._screen, selected_language)
                        new_game.main_loop()
                    return
                if main_menu_clicked:
                    # Return to main menu (exit game loop)
                    return
            else:
                self.update(delta_time) # Delegate update to abstract method
                # Draw words and projectiles during active gameplay
                for word in self._word_objects:
                    word.draw(self._screen, self._active_string)
                for proj in self._projectiles:
                    proj.draw(self._screen)

            pygame.display.flip()

if __name__ == '__main__':
    # Initialize Pygame once for both screens
    pygame.init() 
    
    # Create the main screen surface that will be used by both selection and game
    game_screen = pygame.display.set_mode((WIDTH, HEIGHT)) 

    # Show language selection screen first
    selected_language = lang_sel_screen.show_language_selection(game_screen)
    
    # If the user quits during language selection (e.g., closes the window), exit the game
    if selected_language is None:
        pygame.quit()
        sys.exit()

    # Now pass the selected language and screen to the Game constructor
    game = Game(game_screen, selected_language) # Pass screen to Game
    game.main_loop()