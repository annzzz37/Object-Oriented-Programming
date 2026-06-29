import pygame
import sys
import os
import subprocess
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import bakunawa_connected_language_selection
import lang_sel_screen_compatible_with_laptops_maybe as lang_sel_screen

# Initialize pygame
pygame.init()

WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game Menu")

# --- Load Background Image ---
try:
    base_path = os.path.dirname(os.path.abspath(__file__))
    image_path = os.path.join(base_path, "Bakunawa Assets", "Pictures", "bakunawa_landscape.png")
    print(f"Loading background image from: {image_path}")
    background_image = pygame.image.load(image_path).convert()
    background_image = pygame.transform.scale(background_image, (WIDTH, HEIGHT))
except Exception as e:
    print(f"Failed to load background image: {e}")
    background_image = None

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GOLD = (218, 165, 32)
RED = (255, 0, 0)
LIGHT_GRAY = (200, 200, 200)

try:
    base_path = os.path.dirname(os.path.abspath(__file__))
    font_path_title = os.path.join(base_path, "Bakunawa Assets", "Fonts", "AldotheApache.ttf")
    font_path_body = os.path.join(base_path, "Bakunawa Assets", "Fonts", "BBTMartiresFree-Regular.ttf")

    font_large = pygame.font.Font(font_path_title, 50)
    font_medium = pygame.font.Font(font_path_body, 40)
    font_small = pygame.font.Font(font_path_body, 30)
    
    # Fonts for the new Credits Screen
    font_credits_title = pygame.font.Font(font_path_title, 48)
    font_credits_role = pygame.font.Font(font_path_title, 36)
    font_credits_name = pygame.font.Font(font_path_body, 28)
    font_credits_skip = pygame.font.Font(font_path_body, 20)

except Exception as e:
    print(f"Custom font loading failed: {e}. Falling back to system fonts.")
    font_large = pygame.font.SysFont("Arial", 50)
    font_medium = pygame.font.SysFont("Arial", 40)
    font_small = pygame.font.SysFont("Arial", 30)
    
    font_credits_title = pygame.font.SysFont("Arial", 48)
    font_credits_role = pygame.font.SysFont("Arial", 36)
    font_credits_name = pygame.font.SysFont("Arial", 28)
    font_credits_skip = pygame.font.SysFont("Arial", 20)

# =========================
# MODEL SECTION (M)
# =========================
# (Settings, state, and data classes)

# No complex data models in this menu script, but settings/state could go here if needed.

# =========================
# VIEW SECTION (V)
# =========================
# (All rendering/UI classes and methods)

class Button:  # VIEW #Encapsulation
    def __init__(self, x, y, w, h, text, font=font_medium, color=LIGHT_GRAY, hover_color=WHITE, text_color=BLACK):
        self.rect = pygame.Rect(x, y, w, h)  #Encapsulation
        self.text = text  #Encapsulation
        self.font = font  #Encapsulation
        self.color = color  #Encapsulation
        self.hover_color = hover_color  #Encapsulation
        self.text_color = text_color  #Encapsulation
        self.hovered = False  #Encapsulation
    def draw(self, surface):  # VIEW #Polymorphism (could be overridden)
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=10)
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    def update(self, mouse_pos):  #Encapsulation
        self.hovered = self.rect.collidepoint(mouse_pos)
    def is_clicked(self, event):  #Encapsulation
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.hovered

class ToggleButton(Button):  # VIEW #Inheritance
    def __init__(self, x, y, w, h, text, state=False, **kwargs):
        super().__init__(x, y, w, h, text, **kwargs)  #Inheritance
        self.state = state  #Encapsulation
    def draw(self, surface):  # VIEW #Polymorphism (overrides Button.draw)
        color = GREEN if self.state else RED
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=10)
        text = f"{self.text}: {'ON' if self.state else 'OFF'}"
        text_surf = self.font.render(text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    def toggle(self):  #Encapsulation
        self.state = not self.state

# =========================
# CONTROLLER + VIEW SECTION (Screens)
# =========================
# (Screens act as both Controller and View: handle events and draw themselves)

class Screen:  # CONTROLLER (base class) #Abstraction
    def __init__(self, manager):
        self.manager = manager  #Encapsulation
    def handle_events(self, events):  #Abstraction #Polymorphism
        pass
    def update(self):  #Abstraction #Polymorphism
        pass
    def draw(self, surface):  #Abstraction #Polymorphism
        pass

class MainMenu(Screen):  # CONTROLLER + VIEW #Inheritance
    def __init__(self, manager):
        super().__init__(manager)  #Inheritance
        cx, cy = WIDTH // 2, HEIGHT // 2
        self.buttons = [
            Button(cx-150, cy-120, 300, 60, "PLAY", color=GREEN, hover_color=(100,255,100)),
            Button(cx-150, cy-40, 300, 60, "HOW TO PLAY", color=BLUE, hover_color=(100,100,255)),
            Button(cx-150, cy+40, 300, 60, "OPTION", color=GOLD, hover_color=(255,255,100)),
            Button(cx-150, cy+120, 300, 60, "CREDITS", color=LIGHT_GRAY, hover_color=WHITE),
            Button(cx-150, cy+200, 300, 60, "EXIT", color=RED, hover_color=(255,100,100)),
        ]  #Encapsulation
    def handle_events(self, events):  #Polymorphism (overrides Screen.handle_events)
        mouse_pos = pygame.mouse.get_pos()
        for btn in self.buttons:
            btn.update(mouse_pos)
        for event in events:
            for i, btn in enumerate(self.buttons):
                if btn.is_clicked(event):
                    if i == 0:
                        # PLAY: Show language selection, then start game
                        selected_language = lang_sel_screen.show_language_selection(screen)
                        if selected_language:
                            game = bakunawa_connected_language_selection.Game(screen, selected_language)
                            game.main_loop()
                    elif i == 1:
                        self.manager.go_to(HelpScreen(self.manager))
                    elif i == 2:
                        self.manager.go_to(OptionScreen(self.manager))
                    elif i == 3:
                        self.manager.go_to(CreditsScreen(self.manager))
                    elif i == 4:
                        pygame.quit()
                        sys.exit()
    def draw(self, surface):  #Polymorphism (overrides Screen.draw)
        if background_image:
            surface.blit(background_image, (0, 0))
        else:
            surface.fill(BLACK)
        title_text = font_large.render("ZACHUNAWA", True, GOLD)
        title_rect = title_text.get_rect(center=(WIDTH//2, 120))
        surface.blit(title_text, title_rect)
        for btn in self.buttons:
            btn.draw(surface)

class HelpScreen(Screen):  # CONTROLLER + VIEW #Inheritance
    def __init__(self, manager):
        super().__init__(manager)  #Inheritance
        self.back_button = Button(50, HEIGHT-80, 150, 50, "BACK", font=font_small)  #Encapsulation
        # Load the how to play guide image
        try:
            base_path = os.path.dirname(os.path.abspath(__file__))
            guide_path = os.path.join(base_path, "Bakunawa Assets", "How To Play", "how_to_play_guide.jpeg")
            self.guide_image = pygame.image.load(guide_path).convert()
            # Scale to fit below the title, leaving some margin
            max_width = WIDTH - 200
            max_height = HEIGHT - 250
            img_w, img_h = self.guide_image.get_size()
            scale = min(max_width / img_w, max_height / img_h, 1)
            new_size = (int(img_w * scale), int(img_h * scale))
            self.guide_image = pygame.transform.scale(self.guide_image, new_size)
        except Exception as e:
            print(f"Failed to load how to play guide image: {e}")
            self.guide_image = None
    def handle_events(self, events):  #Polymorphism (overrides Screen.handle_events)
        mouse_pos = pygame.mouse.get_pos()
        self.back_button.update(mouse_pos)
        for event in events:
            if self.back_button.is_clicked(event):
                self.manager.go_to(MainMenu(self.manager))
    def draw(self, surface):  #Polymorphism (overrides Screen.draw)
        if background_image:
            surface.blit(background_image, (0, 0))
        else:
            surface.fill(BLACK)
        title = font_large.render("HOW TO PLAY", True, GOLD)
        surface.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        # Draw the guide image centered below the title
        if self.guide_image:
            img_rect = self.guide_image.get_rect(center=(WIDTH//2, HEIGHT//2 + 50))
            surface.blit(self.guide_image, img_rect)
        self.back_button.draw(surface)

class OptionScreen(Screen):  # CONTROLLER + VIEW #Inheritance
    def __init__(self, manager):
        super().__init__(manager)  #Inheritance
        self.music_toggle = ToggleButton(WIDTH//2-150, 250, 300, 60, "Music", state=True)  #Encapsulation
        self.sfx_toggle = ToggleButton(WIDTH//2-150, 350, 300, 60, "Sound Effects", state=True)  #Encapsulation
        self.back_button = Button(50, HEIGHT-80, 150, 50, "BACK", font=font_small)  #Encapsulation
    def handle_events(self, events):  #Polymorphism (overrides Screen.handle_events)
        mouse_pos = pygame.mouse.get_pos()
        self.music_toggle.update(mouse_pos)
        self.sfx_toggle.update(mouse_pos)
        self.back_button.update(mouse_pos)
        for event in events:
            if self.music_toggle.is_clicked(event):
                self.music_toggle.toggle()
            if self.sfx_toggle.is_clicked(event):
                self.sfx_toggle.toggle()
            if self.back_button.is_clicked(event):
                self.manager.go_to(MainMenu(self.manager))
    def draw(self, surface):  #Polymorphism (overrides Screen.draw)
        if background_image:
            surface.blit(background_image, (0, 0))
        else:
            surface.fill(BLACK)
        title = font_large.render("OPTIONS", True, GOLD)
        surface.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        self.music_toggle.draw(surface)
        self.sfx_toggle.draw(surface)
        self.back_button.draw(surface)

class CreditsScreen(Screen):  # CONTROLLER + VIEW #Inheritance
    def __init__(self, manager):
        super().__init__(manager)  #Inheritance
        self.back_button = Button(50, HEIGHT - 80, 150, 50, "BACK", font=font_small)  #Encapsulation
        
        self.credits_data = [
            ("Project Manager", ["Dhandrei Justin Blanco"]),
            ("Lead Engineer", ["Arsher Ampon"]),
            ("Junior Developer", ["Aldred Custodio", "Brent Liongson"]),
            ("Senior Developer", ["Pearl Ann Mergilla"]),
            ("Quality and Test Engineer", ["Zach Desacula"])
        ]

        self.surfaces = []
        y_offset = 150

        for role, names in self.credits_data:
            role_surf = font_credits_role.render(role, True, WHITE)
            self.surfaces.append((role_surf, WIDTH // 2 - role_surf.get_width() // 2, y_offset))
            y_offset += 50
            
            for name in names:
                name_surf = font_credits_name.render(name, True, LIGHT_GRAY)
                self.surfaces.append((name_surf, WIDTH // 2 - name_surf.get_width() // 2, y_offset))
                y_offset += 35
            
            y_offset += 25

    def handle_events(self, events):  #Polymorphism (overrides Screen.handle_events)
        mouse_pos = pygame.mouse.get_pos()
        self.back_button.update(mouse_pos)
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.manager.go_to(MainMenu(self.manager))
            if self.back_button.is_clicked(event):
                self.manager.go_to(MainMenu(self.manager))

    def draw(self, surface):  #Polymorphism (overrides Screen.draw)
        surface.fill(BLACK)
        if background_image:
            surface.blit(background_image, (0, 0))
        else:
            surface.fill(BLACK)
        pygame.draw.line(surface, WHITE, (100, 80), (WIDTH - 100, 80), 2)
        pygame.draw.line(surface, WHITE, (100, HEIGHT - 120), (WIDTH - 100, HEIGHT - 120), 2)

        title_surf = font_large.render("CREDITS", True, WHITE)
        surface.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 100))

        # --- Column 1 Data ---
        credits_col1 = [
            ("Project Manager", ["Dhandrei Justin Blanco"]),
            ("Lead Engineer", ["Arsher Ampon"]),
            ("Junior Developer", ["Aldred Custodio", "Brent Liongson"]),
        ]
        credits_col2 = [
            ("Senior Developer", ["Pearl Ann Mergilla"]),
            ("Quality and Test Engineer", ["Zach Desacula"]),
        ]
        spacing = 8
        # --- Draw Column 1 ---
        col1_x = WIDTH // 3
        y1 = 180
        for role, names in credits_col1:
            for name in names:
                name_surf = font_medium.render(name, True, WHITE)
                surface.blit(name_surf, (col1_x - name_surf.get_width() // 2, y1))
                y1 += name_surf.get_height() + 2
                role_surf = font_small.render(role, True, WHITE)
                surface.blit(role_surf, (col1_x - role_surf.get_width() // 2, y1))
                y1 += role_surf.get_height() + spacing
            y1 += 8
        # --- Draw Column 2 ---
        col2_x = WIDTH * 2 // 3
        y2 = 180
        for role, names in credits_col2:
            for name in names:
                name_surf = font_medium.render(name, True, WHITE)
                surface.blit(name_surf, (col2_x - name_surf.get_width() // 2, y2))
                y2 += name_surf.get_height() + 2
                role_surf = font_small.render(role, True, WHITE)
                surface.blit(role_surf, (col2_x - role_surf.get_width() // 2, y2))
                y2 += role_surf.get_height() + spacing
            y2 += 8
        self.back_button.draw(surface)

# =========================
# CONTROLLER SECTION (ScreenManager, main loop)
# =========================

class ScreenManager:  # CONTROLLER #Encapsulation
    def __init__(self):
        self.current = MainMenu(self)  #Encapsulation
    def go_to(self, screen):  #Encapsulation
        self.current = screen
    def handle_events(self, events):  #Polymorphism
        self.current.handle_events(events)
    def update(self):  #Polymorphism
        self.current.update()
    def draw(self, surface):  #Polymorphism
        self.current.draw(surface)

def main():  # CONTROLLER #Encapsulation
    running = True  #Encapsulation
    clock = pygame.time.Clock()  #Encapsulation
    manager = ScreenManager()  #Encapsulation
    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
        manager.handle_events(events)
        manager.update()
        manager.draw(screen)
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
