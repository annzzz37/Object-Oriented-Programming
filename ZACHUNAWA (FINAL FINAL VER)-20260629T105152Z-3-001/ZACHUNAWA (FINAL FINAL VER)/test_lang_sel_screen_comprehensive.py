import unittest
import pygame
import sys
import os
from unittest.mock import Mock, patch, MagicMock

# Add the current directory to the path so we can import the module
sys.path.insert(0, os.path.dirname(__file__))

# Import the classes we want to test
from lang_sel_screen_compatible_with_laptops_maybe import (
    UIElement, Button, Image, show_language_selection,
    WIDTH, HEIGHT, BASE_ASSET_PATH, get_asset_path
)


class TestUIElement(unittest.TestCase):
    """Test the UIElement abstract base class"""
    
    def setUp(self):
        pygame.init()
    
    def tearDown(self):
        pygame.quit()
    
    def test_uielement_initialization(self):
        """Test UIElement initialization"""
        # Create a concrete subclass for testing
        class ConcreteUIElement(UIElement):
            def draw(self, surface, *args, **kwargs):
                pass
        
        element = ConcreteUIElement(100, 200)
        self.assertEqual(element.xpos, 100)
        self.assertEqual(element.ypos, 200)
    
    def test_uielement_properties(self):
        """Test UIElement property getters and setters"""
        class ConcreteUIElement(UIElement):
            def draw(self, surface, *args, **kwargs):
                pass
        
        element = ConcreteUIElement(100, 200)
        
        # Test xpos property
        self.assertEqual(element.xpos, 100)
        element.xpos = 150
        self.assertEqual(element.xpos, 150)
        
        # Test ypos property
        self.assertEqual(element.ypos, 200)
        element.ypos = 250
        self.assertEqual(element.ypos, 250)
    
    def test_uielement_abstract_method(self):
        """Test that UIElement cannot be instantiated directly"""
        with self.assertRaises(TypeError):
            UIElement(100, 200)


class TestButton(unittest.TestCase):
    """Test the Button class"""
    
    def setUp(self):
        pygame.init()
        self.mock_font = Mock()
        self.mock_surface = Mock()
        
        # Mock font rendering
        self.mock_text_surface = Mock()
        self.mock_text_surface.get_width.return_value = 100
        self.mock_text_surface.get_height.return_value = 30
        self.mock_font.render.return_value = self.mock_text_surface
    
    def tearDown(self):
        pygame.quit()
    
    def test_button_initialization(self):
        """Test Button initialization with default parameters"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        self.assertEqual(button.xpos, 100)
        self.assertEqual(button.ypos, 200)
        self.assertEqual(button.text, "Test")
        self.assertEqual(button._font, self.mock_font)
        self.assertEqual(button._surface, self.mock_surface)
        self.assertEqual(button.width, 400)
        self.assertEqual(button.height, 70)
        self.assertEqual(button._border_radius, 6)
        self.assertEqual(button._normal_color, (215, 181, 70))
        self.assertEqual(button._hover_color, (190, 89, 135))
        self.assertEqual(button._click_color, (190, 35, 35))
        self.assertFalse(button.clicked)
    
    def test_button_initialization_custom_parameters(self):
        """Test Button initialization with custom parameters"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface,
                       width=300, height=50, border_radius=10,
                       normal_color=(255, 0, 0), hover_color=(0, 255, 0), click_color=(0, 0, 255))
        
        self.assertEqual(button.width, 300)
        self.assertEqual(button.height, 50)
        self.assertEqual(button._border_radius, 10)
        self.assertEqual(button._normal_color, (255, 0, 0))
        self.assertEqual(button._hover_color, (0, 255, 0))
        self.assertEqual(button._click_color, (0, 0, 255))
    
    def test_button_properties(self):
        """Test Button property getters"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        self.assertEqual(button.text, "Test")
        self.assertEqual(button.clicked, False)
        self.assertEqual(button.width, 400)
        self.assertEqual(button.height, 70)
    
    def test_button_draw_normal_state(self):
        """Test Button draw method in normal state"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Mock mouse position not over button
        mouse_pos = (50, 50)
        mouse_clicked = False
        
        with patch('pygame.draw.rect') as mock_draw_rect:
            result = button.draw(mouse_pos, mouse_clicked)
            
            # Verify normal color was used
            mock_draw_rect.assert_any_call(self.mock_surface, (215, 181, 70), button._rect, border_radius=6)
            # Verify border was drawn
            mock_draw_rect.assert_any_call(self.mock_surface, pygame.Color('white'), button._rect, 2, border_radius=6)
            # Verify text was rendered
            self.mock_font.render.assert_called_once_with("Test", True, pygame.Color('white'))
            # Verify text was blitted
            self.mock_surface.blit.assert_called_once()
            # Verify return value
            self.assertFalse(result)
            self.assertFalse(button.clicked)
    
    def test_button_draw_hover_state(self):
        """Test Button draw method in hover state"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Mock mouse position over button
        mouse_pos = (150, 250)
        mouse_clicked = False
        
        with patch('pygame.draw.rect') as mock_draw_rect:
            result = button.draw(mouse_pos, mouse_clicked)
            
            # Verify hover color was used
            mock_draw_rect.assert_any_call(self.mock_surface, (190, 89, 135), button._rect, border_radius=6)
            # Verify return value
            self.assertFalse(result)
            self.assertFalse(button.clicked)
    
    def test_button_draw_clicked_state(self):
        """Test Button draw method in clicked state"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Mock mouse position over button and clicked
        mouse_pos = (150, 250)
        mouse_clicked = True
        
        with patch('pygame.draw.rect') as mock_draw_rect:
            result = button.draw(mouse_pos, mouse_clicked)
            
            # Verify click color was used
            mock_draw_rect.assert_any_call(self.mock_surface, (190, 35, 35), button._rect, border_radius=6)
            # Verify return value
            self.assertTrue(result)
            self.assertTrue(button.clicked)
    
    def test_button_draw_text_positioning(self):
        """Test Button text positioning in draw method"""
        button = Button(100, 200, "Test", self.mock_font, self.mock_surface)
        
        # Mock text surface with specific dimensions
        self.mock_text_surface.get_width.return_value = 80
        self.mock_text_surface.get_height.return_value = 25
        
        mouse_pos = (50, 50)
        mouse_clicked = False
        
        with patch('pygame.draw.rect'):
            button.draw(mouse_pos, mouse_clicked)
            
            # Verify text was positioned correctly
            expected_x = 100 + (400 - 80) // 2
            expected_y = 200 + (70 - 25) // 2
            self.mock_surface.blit.assert_called_once_with(self.mock_text_surface, (expected_x, expected_y))


class TestImage(unittest.TestCase):
    """Test the Image class"""
    
    def setUp(self):
        pygame.init()
        self.mock_surface = Mock()
    
    def tearDown(self):
        pygame.quit()
    
    @patch('pygame.image.load')
    @patch('pygame.transform.scale')
    def test_image_initialization_success(self, mock_scale, mock_load):
        """Test Image initialization with successful image loading"""
        # Mock successful image loading
        mock_image = Mock()
        mock_convert_alpha = Mock()
        mock_image.convert_alpha.return_value = mock_convert_alpha
        mock_load.return_value = mock_image
        mock_scale.return_value = mock_convert_alpha
        
        image = Image("test_image.png", 200, 150, 100, 200)
        
        self.assertEqual(image.xpos, 100)
        self.assertEqual(image.ypos, 200)
        self.assertEqual(image._image, mock_convert_alpha)
        
        # Verify image was loaded, converted, and scaled
        mock_load.assert_called_once()
        mock_image.convert_alpha.assert_called_once()
        mock_scale.assert_called_once_with(mock_convert_alpha, (200, 150))
    
    @patch('pygame.image.load')
    @patch('pygame.transform.scale')
    def test_image_initialization_failure(self, mock_scale, mock_load):
        """Test Image initialization with failed image loading"""
        # Mock failed image loading
        mock_load.side_effect = pygame.error("Image not found")
        
        with patch('pygame.Surface') as mock_surface_class:
            mock_surface = Mock()
            mock_surface_class.return_value = mock_surface
            
            with patch('pygame.font.SysFont') as mock_sysfont:
                mock_font = Mock()
                mock_sysfont.return_value = mock_font
                
                mock_text_surface = Mock()
                mock_font.render.return_value = mock_text_surface
                
                image = Image("missing_image.png", 200, 150, 100, 200)
                
                self.assertEqual(image.xpos, 100)
                self.assertEqual(image.ypos, 200)
                self.assertEqual(image._image, mock_surface)
                
                # Verify fallback surface was created
                mock_surface_class.assert_called_once_with((200, 150), pygame.SRCALPHA)
                mock_surface.fill.assert_called_once_with((100, 0, 0, 150))
                mock_sysfont.assert_called_once_with("Arial", 30)
                mock_font.render.assert_called_once_with("MISSING IMG!", True, (255, 255, 255))
    
    @patch('pygame.image.load')
    @patch('pygame.transform.scale')
    def test_image_draw(self, mock_scale, mock_load):
        """Test Image draw method"""
        # Mock successful image loading
        mock_image = Mock()
        mock_load.return_value = mock_image
        mock_scale.return_value = mock_image
        
        image = Image("test_image.png", 200, 150, 100, 200)
        
        # Test drawing
        image.draw(self.mock_surface)
        
        # Verify image was blitted to surface
        self.mock_surface.blit.assert_called_once_with(mock_image, (100, 200))


class TestUtilityFunctions(unittest.TestCase):
    """Test utility functions"""
    
    def test_get_asset_path(self):
        """Test get_asset_path function"""
        relative_path = "test/path/file.png"
        expected_path = os.path.join(BASE_ASSET_PATH, relative_path)
        result = get_asset_path(relative_path)
        self.assertEqual(result, expected_path)
    
    def test_constants(self):
        """Test constants"""
        self.assertEqual(WIDTH, 1200)
        self.assertEqual(HEIGHT, 700)
        self.assertEqual(BASE_ASSET_PATH, os.path.dirname(__file__))


class TestShowLanguageSelection(unittest.TestCase):
    """Test the show_language_selection function"""
    
    def setUp(self):
        pygame.init()
        pygame.display.set_mode((WIDTH, HEIGHT))  # Ensure video mode is set
        self.mock_screen = pygame.Surface((WIDTH, HEIGHT))
    
    def tearDown(self):
        pygame.quit()
    
    def test_show_language_selection_function_exists(self):
        """Test that show_language_selection function exists and is callable"""
        from lang_sel_screen_compatible_with_laptops_maybe import show_language_selection
        self.assertTrue(callable(show_language_selection))
    
    def test_show_language_selection_import(self):
        """Test that we can import the function without errors"""
        try:
            from lang_sel_screen_compatible_with_laptops_maybe import show_language_selection
            self.assertTrue(True)  # If we get here, import succeeded
        except Exception as e:
            self.fail(f"Import failed: {e}")
    
    def test_show_language_selection_signature(self):
        """Test that show_language_selection has the expected signature"""
        import inspect
        from lang_sel_screen_compatible_with_laptops_maybe import show_language_selection
        
        sig = inspect.signature(show_language_selection)
        params = list(sig.parameters.keys())
        
        # Should take one parameter (screen)
        self.assertEqual(len(params), 1)
        self.assertEqual(params[0], 'screen')


if __name__ == '__main__':
    unittest.main(verbosity=2) 