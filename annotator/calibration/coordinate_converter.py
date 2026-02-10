"""
Coordinate conversion between pixel and data space.
"""

from typing import Tuple, Dict


class CoordinateConverter:
    """Converts between pixel coordinates and data coordinates."""
    
    def __init__(self, reference: Dict):
        """
        Initialize the coordinate converter.
        
        Args:
            reference: Dictionary containing calibration data with keys:
                - x_pixels: List of 2 (x, y) tuples for X axis reference points
                - x_data: List of 2 float values for X axis reference values
                - y_pixels: List of 2 (x, y) tuples for Y axis reference points
                - y_data: List of 2 float values for Y axis reference values
        """
        self.x1_pix, self.x2_pix = reference["x_pixels"]
        self.x1_data, self.x2_data = reference["x_data"]
        self.y1_pix, self.y2_pix = reference["y_pixels"]
        self.y1_data, self.y2_data = reference["y_data"]
        
    def pixel_to_data(self, pixel_point: Tuple[int, int]) -> Tuple[float, float]:
        """
        Convert pixel coordinates to data coordinates.
        
        Args:
            pixel_point: (x, y) pixel coordinates
            
        Returns:
            (x, y) data coordinates
        """
        x_pix, y_pix = pixel_point
        
        x_data = self._convert_x(x_pix)
        y_data = self._convert_y(y_pix)
        
        return x_data, y_data
        
    def _convert_x(self, x_pix: int) -> float:
        """Convert X pixel coordinate to data coordinate."""
        return self.x1_data + (x_pix - self.x1_pix[0]) * \
               (self.x2_data - self.x1_data) / (self.x2_pix[0] - self.x1_pix[0])
               
    def _convert_y(self, y_pix: int) -> float:
        """Convert Y pixel coordinate to data coordinate."""
        return self.y1_data + (y_pix - self.y1_pix[1]) * \
               (self.y2_data - self.y1_data) / (self.y2_pix[1] - self.y1_pix[1])
