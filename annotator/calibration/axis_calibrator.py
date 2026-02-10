"""
Axis calibration for scatter plot coordinate mapping.
"""

from typing import List, Tuple, Dict
from display.image_display import ImageDisplay
from display.dialogs import DialogManager


class AxisCalibrator:
    """Handles axis calibration for converting pixel to data coordinates."""
    
    # Color constants (BGR format)
    X_AXIS_COLOR = (0, 255, 0)  # Green
    Y_AXIS_COLOR = (0, 0, 255)  # Red
    
    def __init__(self, image_display: ImageDisplay, dialog_manager: DialogManager):
        """
        Initialize the axis calibrator.
        
        Args:
            image_display: Image display manager
            dialog_manager: Dialog manager for user input
        """
        self.image_display = image_display
        self.dialog_manager = dialog_manager
        
    def calibrate(self) -> Dict:
        """
        Perform full axis calibration.
        
        Returns:
            Dictionary containing reference pixel and data coordinates for both axes
        """
        # Calibrate X axis
        x_pixels = self._calibrate_axis(
            axis_name="X",
            color=self.X_AXIS_COLOR,
            instruction="Click 2 points on X axis (left to right)."
        )
        x_data = self._get_axis_values("X", 2)
        
        # Calibrate Y axis
        y_pixels = self._calibrate_axis(
            axis_name="Y",
            color=self.Y_AXIS_COLOR,
            instruction="Click 2 points on Y axis (bottom to top)."
        )
        y_data = self._get_axis_values("Y", 2)
        
        # Convert to original image scale
        x_pixels_orig = [
            self.image_display.to_original_pixels(x, y) for x, y in x_pixels
        ]
        y_pixels_orig = [
            self.image_display.to_original_pixels(x, y) for x, y in y_pixels
        ]
        
        return {
            "x_pixels": x_pixels_orig,
            "x_data": x_data,
            "y_pixels": y_pixels_orig,
            "y_data": y_data
        }
        
    def _calibrate_axis(
        self,
        axis_name: str,
        color: Tuple[int, int, int],
        instruction: str
    ) -> List[Tuple[int, int]]:
        """
        Calibrate a single axis by collecting reference points.
        
        Args:
            axis_name: Name of the axis ("X" or "Y")
            color: BGR color for marking points
            instruction: Instruction message to show user
            
        Returns:
            List of two (x, y) pixel coordinate tuples (in display scale)
        """
        points = []
        img = self.image_display.get_working_copy()
        
        def mouse_callback(event, x, y, flags, param):
            if event == 1 and len(points) < 2:  # cv2.EVENT_LBUTTONDOWN = 1
                points.append((x, y))
                self.image_display.draw_point((x, y), color)
                
        self.image_display.set_mouse_callback(mouse_callback)
        self.dialog_manager.show_info(f"{axis_name} Axis", instruction)
        
        # Wait for user to click two points
        while len(points) < 2:
            key = self.image_display.wait_for_key()
            
            # ESC key to undo last point
            if key == 27 and points:
                points.pop()
                self.image_display.reload()
                # Redraw remaining points
                for pt in points:
                    self.image_display.draw_point(pt, color)
                    
        return points
        
    def _get_axis_values(self, axis_name: str, num_points: int) -> List[float]:
        """
        Get real-world data values for reference points.
        
        Args:
            axis_name: Name of the axis ("X" or "Y")
            num_points: Number of values to collect
            
        Returns:
            List of float values
        """
        values = []
        for i in range(num_points):
            val = self.dialog_manager.ask_float(
                f"{axis_name} Axis Value",
                f"Enter real {axis_name} value for point {i + 1}"
            )
            values.append(val)
        return values
