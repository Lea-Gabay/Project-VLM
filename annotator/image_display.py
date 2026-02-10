"""
Image display and manipulation using OpenCV.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple


class ImageDisplay:
    """Manages image display and resizing for the labeling tool."""
    
    def __init__(self, window_name: str = "Image", max_height: int = 900):
        """
        Initialize the image display manager.
        
        Args:
            window_name: Name of the OpenCV window
            max_height: Maximum height for displayed images (scales down if needed)
        """
        self.window_name = window_name
        self.max_height = max_height
        self.original_image = None
        self.display_image = None
        self.current_path = None
        self.scale_factor = 1.0
        
    def load_image(self, image_path: Path) -> bool:
        """
        Load and display an image.
        
        Args:
            image_path: Path to the image file
            
        Returns:
            True if image loaded successfully, False otherwise
        """
        self.current_path = image_path
        img = cv2.imread(str(image_path))
        
        if img is None:
            return False
            
        self.original_image = img
        self._resize_for_display()
        self._center_window()
        self.show()
        
        return True
    
    def _center_window(self):
        """Center the OpenCV window on screen."""
        if self.display_image is None:
            return
            
        # Get screen dimensions (approximation - works on most systems)
        # Note: OpenCV doesn't have a direct way to get screen size,
        # so we position the window at a reasonable location
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        
        # Get window size
        height, width = self.display_image.shape[:2]
        
        # Position window - centered horizontally, slightly offset from top
        # Approximate screen center (this works for most common resolutions)
        x_position = max(0, (1920 - width) // 2)  # Assume 1920 width
        y_position = max(0, (1080 - height) // 2 - 50)  # Assume 1080 height, slight offset up
        
        cv2.moveWindow(self.window_name, x_position, y_position)
        cv2.resizeWindow(self.window_name, width, height)
        
    def _resize_for_display(self):
        """Resize image if it exceeds max_height."""
        if self.original_image is None:
            return
            
        orig_height = self.original_image.shape[0]
        orig_width = self.original_image.shape[1]
        
        if orig_height > self.max_height:
            self.scale_factor = self.max_height / orig_height
            new_width = int(orig_width * self.scale_factor)
            self.display_image = cv2.resize(
                self.original_image,
                (new_width, self.max_height),
                interpolation=cv2.INTER_AREA
            )
            print(f"→ Resized to height {self.max_height}px (scale={self.scale_factor:.2f})")
        else:
            self.scale_factor = 1.0
            self.display_image = self.original_image.copy()
            
    def reload(self):
        """Reload the current image from disk (clears all drawings)."""
        if self.current_path:
            self.load_image(self.current_path)
            
    def get_working_copy(self) -> np.ndarray:
        """Get a fresh copy of the display image for drawing."""
        return self.display_image.copy()
        
    def show(self, wait_time: int = 1):
        """
        Display the current image.
        
        Args:
            wait_time: Time to wait in milliseconds (default: 1)
        """
        if self.display_image is not None:
            cv2.imshow(self.window_name, self.display_image)
            cv2.waitKey(wait_time)
            
    def update_display(self, image: np.ndarray):
        """
        Update the displayed image.
        
        Args:
            image: New image to display
        """
        self.display_image = image
        self.show()
        
    def set_mouse_callback(self, callback):
        """
        Set mouse callback for the window.
        
        Args:
            callback: Mouse callback function
        """
        cv2.setMouseCallback(self.window_name, callback)
        
    def draw_point(self, point: Tuple[int, int], color: Tuple[int, int, int], radius: int = 5):
        """
        Draw a point on the current display image.
        
        Args:
            point: (x, y) coordinates
            color: BGR color tuple
            radius: Circle radius
        """
        if self.display_image is not None:
            cv2.circle(self.display_image, point, radius, color, -1)
            self.show()
            
    def wait_for_key(self, delay: int = 50) -> int:
        """
        Wait for a key press.
        
        Args:
            delay: Time to wait in milliseconds
            
        Returns:
            Key code (0xFF masked)
        """
        return cv2.waitKey(delay) & 0xFF
    
    def to_original_pixels(self, x: float, y: float) -> Tuple[float, float]:
        """
        Convert display pixel coordinates to original image pixel coordinates.
        
        Args:
            x: X coordinate in display image
            y: Y coordinate in display image
            
        Returns:
            (x, y) coordinates in original image scale
        """
        return (x / self.scale_factor, y / self.scale_factor)
    
    def get_scale_factor(self) -> float:
        """
        Get the current scale factor between display and original image.
        
        Returns:
            Scale factor (1.0 = no scaling)
        """
        return self.scale_factor
