import unittest
import pygame
import sys
import os
import math
from unittest.mock import Mock, patch

# Add the Bakunawa Assets directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'Bakunawa Assets'))

# Import the classes we want to test
from bakunawa_connected_language_selection import (
    get_asset_path, remove_accents, LANGUAGE_WORD_FILES, 
    WIKA_DISPLAY_NAMES, PALETTE
)


class TestUtilityFunctions(unittest.TestCase):
    """Test utility functions"""
    
    def test_get_asset_path(self):
        """Test get_asset_path function with various path formats"""
        # Test with normal relative path
        result = get_asset_path("test/path")
        self.assertIsInstance(result, str)
        self.assertIn("test", result)
        self.assertIn("path", result)
        
        # Test with leading slash
        result = get_asset_path("/test/path")
        self.assertIsInstance(result, str)
        self.assertIn("test", result)
        self.assertIn("path", result)
        
        # Test with multiple leading slashes
        result = get_asset_path("///test/path")
        self.assertIsInstance(result, str)
        self.assertIn("test", result)
        self.assertIn("path", result)
        
        # Test with empty path
        result = get_asset_path("")
        self.assertIsInstance(result, str)
    
    def test_remove_accents(self):
        """Test remove_accents function with various accented characters"""
        # Test with no accents
        self.assertEqual(remove_accents("hello"), "hello")
        self.assertEqual(remove_accents("WORLD"), "WORLD")
        self.assertEqual(remove_accents("123"), "123")
        
        # Test with accented characters
        self.assertEqual(remove_accents("café"), "cafe")
        self.assertEqual(remove_accents("naïve"), "naive")
        self.assertEqual(remove_accents("résumé"), "resume")
        self.assertEqual(remove_accents("façade"), "facade")
        self.assertEqual(remove_accents("jalapeño"), "jalapeno")
        
        # Test with mixed characters
        self.assertEqual(remove_accents("Héllö Wörld"), "Hello World")
        self.assertEqual(remove_accents("Café au lait"), "Cafe au lait")
        
        # Test with empty string
        self.assertEqual(remove_accents(""), "")
        
        # Test with special characters
        self.assertEqual(remove_accents("ñ"), "n")
        self.assertEqual(remove_accents("ü"), "u")
        self.assertEqual(remove_accents("é"), "e")


class TestConstants(unittest.TestCase):
    """Test constants and configuration"""
    
    def test_language_word_files(self):
        """Test LANGUAGE_WORD_FILES constant"""
        self.assertIsInstance(LANGUAGE_WORD_FILES, dict)
        
        # Check all required languages are present
        required_languages = ["Filipino", "Cebuano", "English", "Hiligaynon", "Tagalog"]
        for lang in required_languages:
            self.assertIn(lang, LANGUAGE_WORD_FILES)
        
        # Check that all paths end with .json
        for path in LANGUAGE_WORD_FILES.values():
            self.assertTrue(path.endswith('.json'))
            self.assertIsInstance(path, str)
            self.assertGreater(len(path), 0)
    
    def test_wika_display_names(self):
        """Test WIKA_DISPLAY_NAMES constant"""
        self.assertIsInstance(WIKA_DISPLAY_NAMES, dict)
        
        # Check all required languages are present
        required_languages = ["Filipino", "Cebuano", "English", "Hiligaynon", "Tagalog"]
        for lang in required_languages:
            self.assertIn(lang, WIKA_DISPLAY_NAMES)
        
        # Check that all values are strings
        for display_name in WIKA_DISPLAY_NAMES.values():
            self.assertIsInstance(display_name, str)
            self.assertGreater(len(display_name), 0)
    
    def test_palette(self):
        """Test PALETTE constant"""
        self.assertIsInstance(PALETTE, dict)
        
        # Check required colors are present
        required_colors = ["teal1", "soft_yellow", "soft_red"]
        for color in required_colors:
            self.assertIn(color, PALETTE)
        
        # Check that all values are valid RGB tuples
        for color_name, color_value in PALETTE.items():
            self.assertIsInstance(color_value, tuple)
            self.assertEqual(len(color_value), 3)
            
            for component in color_value:
                self.assertIsInstance(component, int)
                self.assertGreaterEqual(component, 0)
                self.assertLessEqual(component, 255)
        
        # Test specific color values
        self.assertEqual(PALETTE["teal1"], (33, 140, 144))
        self.assertEqual(PALETTE["soft_yellow"], (215, 181, 70))
        self.assertEqual(PALETTE["soft_red"], (180, 60, 60))


class TestSoundWaveProjectile(unittest.TestCase):
    """Test the SoundWaveProjectile class"""
    
    def setUp(self):
        pygame.init()
    
    def tearDown(self):
        pygame.quit()
    
    def test_projectile_initialization(self):
        """Test SoundWaveProjectile initialization with default parameters"""
        from bakunawa_connected_language_selection import SoundWaveProjectile
        
        projectile = SoundWaveProjectile(100, 200, 300, 400)
        
        self.assertEqual(projectile.x, 100.0)
        self.assertEqual(projectile.y, 200.0)
        self.assertEqual(projectile._target_x, 300)
        self.assertEqual(projectile._target_y, 400)
        self.assertEqual(projectile._speed, 25)
        self.assertEqual(projectile._base_radius, 30)
        self.assertEqual(projectile._thickness, 4)
        self.assertEqual(projectile._color, (255, 255, 255))
        self.assertFalse(projectile.done)
    
    def test_projectile_initialization_custom_params(self):
        """Test SoundWaveProjectile initialization with custom parameters"""
        from bakunawa_connected_language_selection import SoundWaveProjectile
        
        projectile = SoundWaveProjectile(0, 0, 100, 100, speed=50, base_radius=40, thickness=6, color=(255, 0, 0))
        
        self.assertEqual(projectile.x, 0.0)
        self.assertEqual(projectile.y, 0.0)
        self.assertEqual(projectile._target_x, 100)
        self.assertEqual(projectile._target_y, 100)
        self.assertEqual(projectile._speed, 50)
        self.assertEqual(projectile._base_radius, 40)
        self.assertEqual(projectile._thickness, 6)
        self.assertEqual(projectile._color, (255, 0, 0))
        self.assertFalse(projectile.done)
    
    def test_projectile_properties(self):
        """Test SoundWaveProjectile properties"""
        from bakunawa_connected_language_selection import SoundWaveProjectile
        
        projectile = SoundWaveProjectile(100, 200, 300, 400)
        
        # Test done property
        self.assertFalse(projectile.done)
        projectile.done = True
        self.assertTrue(projectile.done)
        projectile.done = False
        self.assertFalse(projectile.done)
        
        # Test other properties
        self.assertEqual(projectile.x, 100.0)
        self.assertEqual(projectile.y, 200.0)
        self.assertEqual(projectile.current_radius, 30)
        self.assertEqual(projectile.thickness, 4)
        self.assertEqual(projectile.color, (255, 255, 255))
    
    def test_projectile_direction_calculation(self):
        """Test projectile direction calculation"""
        from bakunawa_connected_language_selection import SoundWaveProjectile
        
        # Test normal case - diagonal movement
        projectile = SoundWaveProjectile(0, 0, 100, 100)
        distance = math.sqrt(projectile._dx**2 + projectile._dy**2)
        self.assertAlmostEqual(distance, 1.0, places=5)
        
        # Test horizontal movement
        projectile = SoundWaveProjectile(0, 0, 100, 0)
        self.assertAlmostEqual(projectile._dx, 1.0, places=5)
        self.assertAlmostEqual(projectile._dy, 0.0, places=5)
        
        # Test vertical movement
        projectile = SoundWaveProjectile(0, 0, 0, 100)
        self.assertAlmostEqual(projectile._dx, 0.0, places=5)
        self.assertAlmostEqual(projectile._dy, 1.0, places=5)
        
        # Test zero distance case
        projectile = SoundWaveProjectile(100, 100, 100, 100)
        self.assertEqual(projectile._dx, 0)
        self.assertEqual(projectile._dy, -1)
    
    @patch('pygame.display.get_surface')
    def test_projectile_update(self, mock_get_surface):
        """Test SoundWaveProjectile update method"""
        from bakunawa_connected_language_selection import SoundWaveProjectile
        
        # Mock pygame display
        mock_surface = Mock()
        mock_surface.get_rect.return_value = pygame.Rect(0, 0, 1200, 700)
        mock_get_surface.return_value = mock_surface
        
        projectile = SoundWaveProjectile(100, 200, 300, 400)
        
        initial_x = projectile.x
        initial_y = projectile.y
        
        # Update the projectile
        projectile.update(0.1)
        
        # Should have moved towards target
        self.assertNotEqual(projectile.x, initial_x)
        self.assertNotEqual(projectile.y, initial_y)
        
        # Radius should fluctuate due to animation
        self.assertIsInstance(projectile.current_radius, (int, float))
        self.assertGreaterEqual(projectile.current_radius, projectile.thickness)
        
        # Test multiple updates
        for _ in range(5):
            old_radius = projectile.current_radius
            projectile.update(0.1)
            # Radius should change due to animation
            self.assertNotEqual(projectile.current_radius, old_radius)


class TestButton(unittest.TestCase):
    """Test the Button class"""
    
    def setUp(self):
        pygame.init()
        self.mock_font = Mock()
        self.mock_surface = Mock()
        
        # Mock font rendering
        self.mock_text_surface = Mock()
        self.mock_text_surface.get_width.return_value = 30
        self.mock_text_surface.get_height.return_value = 15
        self.mock_font.render.return_value = self.mock_text_surface
    
    def tearDown(self):
        pygame.quit()
    
    def test_button_initialization(self):
        """Test Button initialization with default parameters"""
        from bakunawa_connected_language_selection import Button
        
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        self.assertEqual(button._xpos, 100)
        self.assertEqual(button._ypos, 200)
        self.assertEqual(button._text, "Test")
        self.assertEqual(button._font, self.mock_font)
        self.assertEqual(button._surface, self.mock_surface)
        self.assertEqual(button._width, 35)
        self.assertEqual(button._height, 35)
        self.assertFalse(button.clicked)
    
    def test_button_initialization_custom_size(self):
        """Test Button initialization with custom size"""
        from bakunawa_connected_language_selection import Button
        
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface, width=50, height=60)
        
        self.assertEqual(button._xpos, 100)
        self.assertEqual(button._ypos, 200)
        self.assertEqual(button._text, "Test")
        self.assertEqual(button._font, self.mock_font)
        self.assertEqual(button._surface, self.mock_surface)
        self.assertEqual(button._width, 50)
        self.assertEqual(button._height, 60)
        self.assertFalse(button.clicked)
    
    def test_button_clicked_property(self):
        """Test Button clicked property"""
        from bakunawa_connected_language_selection import Button
        
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Test initial state
        self.assertFalse(button.clicked)
        
        # Test setting to True
        button._clicked = True
        self.assertTrue(button.clicked)
        
        # Test setting to False
        button._clicked = False
        self.assertFalse(button.clicked)
    
    @patch('pygame.draw.circle')
    @patch('pygame.draw.rect')
    def test_button_draw_circle_button(self, mock_rect, mock_circle):
        """Test Button draw_circle_button method"""
        from bakunawa_connected_language_selection import Button
        
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Test with mouse not over button
        result = button.draw_circle_button((50, 50), False)
        self.assertFalse(result)
        
        # Test with mouse over button but not clicked
        result = button.draw_circle_button((100, 200), False)
        self.assertFalse(result)
        
        # Test with mouse over button and clicked
        result = button.draw_circle_button((100, 200), True)
        self.assertTrue(result)
        
        # Test edge cases - mouse at button boundaries
        result = button.draw_circle_button((100, 200), True)  # Center
        self.assertTrue(result)
        
        result = button.draw_circle_button((117, 217), True)  # Edge
        self.assertTrue(result)
        
        result = button.draw_circle_button((83, 183), True)   # Edge
        self.assertTrue(result)
    
    @patch('pygame.draw.rect')
    def test_button_draw_rect_button(self, mock_rect):
        """Test Button draw_rect_button method"""
        from bakunawa_connected_language_selection import Button
        
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Test with mouse not over button
        result = button.draw_rect_button((50, 50), False)
        self.assertFalse(result)
        
        # Test with mouse over button but not clicked
        result = button.draw_rect_button((100, 200), False)
        self.assertFalse(result)
        
        # Test with mouse over button and clicked
        result = button.draw_rect_button((100, 200), True)
        self.assertTrue(result)
        
        # Test with mouse at button center and clicked
        result = button.draw_rect_button((117, 217), True)  # Center of button
        self.assertTrue(result)


class TestImage(unittest.TestCase):
    """Test the Image class"""
    
    def setUp(self):
        pygame.init()
        self.mock_img = Mock()
    
    def tearDown(self):
        pygame.quit()
    
    @patch('pygame.transform.scale')
    def test_image_initialization(self, mock_scale):
        """Test Image initialization"""
        from bakunawa_connected_language_selection import Image
        
        # Mock the scaled image
        mock_scaled_img = Mock()
        mock_scale.return_value = mock_scaled_img
        
        image = Image(self.mock_img, 100, 200, 300, 400)
        
        # Verify pygame.transform.scale was called
        mock_scale.assert_called_once_with(self.mock_img, (100, 200))
        
        # Test that the image was stored correctly
        self.assertEqual(image._image, mock_scaled_img)
        self.assertEqual(image._xpos, 300)
        self.assertEqual(image._ypos, 400)
    
    @patch('pygame.transform.scale')
    def test_image_draw(self, mock_scale):
        """Test Image draw method"""
        from bakunawa_connected_language_selection import Image
        
        # Mock the scaled image
        mock_scaled_img = Mock()
        mock_scale.return_value = mock_scaled_img
        
        image = Image(self.mock_img, 100, 200, 300, 400)
        mock_surface = Mock()
        
        # Should not raise any exceptions
        image.draw(mock_surface)
        
        # Verify that blit was called with correct parameters
        mock_surface.blit.assert_called_once_with(mock_scaled_img, (300, 400))


class TestGameState(unittest.TestCase):
    """Test the GameState abstract class"""
    
    def setUp(self):
        pygame.init()
        self.mock_screen = Mock()
    
    def tearDown(self):
        pygame.quit()
    
    def test_game_state_initialization(self):
        """Test GameState initialization through concrete implementation"""
        from bakunawa_connected_language_selection import GameState
        
        # Create a concrete implementation for testing
        class ConcreteGameState(GameState):
            def handle_event(self, event):
                pass
            
            def update(self, delta_time):
                pass
            
            def draw(self, mouse_pos, mouse_clicked):
                pass
        
        game_state = ConcreteGameState(self.mock_screen)
        self.assertEqual(game_state._screen, self.mock_screen)


if __name__ == '__main__':
    unittest.main(verbosity=2) 