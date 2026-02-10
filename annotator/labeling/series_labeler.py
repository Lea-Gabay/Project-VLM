"""
Series labeling for scatter plot data points.
"""

from typing import List, Tuple, Dict
from image_display import ImageDisplay
from display.dialogs import DialogManager
from calibration.coordinate_converter import CoordinateConverter


class SeriesLabeler:
    """Handles labeling of data series in scatter plots."""
    
    # Color for data points (BGR format)
    POINT_COLOR = (255, 255, 0)  # Cyan
    
    def __init__(
        self,
        image_display: ImageDisplay,
        dialog_manager: DialogManager,
        reference: Dict,
        axis_names: Dict
    ):
        """
        Initialize the series labeler.
        
        Args:
            image_display: Image display manager
            dialog_manager: Dialog manager for user input
            reference: Calibration reference data
            axis_names: Dictionary with 'x' and 'y' axis names
        """
        self.image_display = image_display
        self.dialog_manager = dialog_manager
        self.converter = CoordinateConverter(reference)
        self.axis_names = axis_names
        
    def label_all_series(self) -> Tuple[Dict, Dict]:
        """
        Label all series for the current image.
        
        Returns:
            Tuple of (series_data, series_pixels) dictionaries
        """
        series_data = {}
        series_pixels = {}
        
        while True:
            series_name = self.dialog_manager.ask_string(
                "Series Name",
                "Enter series name (Cancel to finish)"
            )
            
            if not series_name:
                break
                
            data, pixels = self._label_series(series_name)
            series_data[series_name] = data
            series_pixels[series_name] = pixels
            
        return series_data, series_pixels
        
    def _label_series(self, series_name: str) -> Tuple[Dict, Dict]:
        """
        Label points for a single series.
        
        Args:
            series_name: Name of the series
            
        Returns:
            Tuple of (data_dict, pixel_dict)
        """
        # Initialize data structures
        x_name = self.axis_names["x"]
        y_name = self.axis_names["y"]
        
        data_dict = {x_name: [], y_name: []}
        pixel_dict = {"pixel_points": []}
        
        # Collect points
        clicked_points = self._collect_points(series_name)
        
        # Convert and store
        for pixel_point in clicked_points:
            # Convert to data coordinates (using display coordinates)
            data_x, data_y = self.converter.pixel_to_data(pixel_point)
            
            # Store data with rounding
            data_dict[x_name].append(round(data_x, 5))
            data_dict[y_name].append(round(data_y, 5))
            
            # Convert to original pixel scale for storage
            x_orig, y_orig = self.image_display.to_original_pixels(
                pixel_point[0], pixel_point[1]
            )
            pixel_dict["pixel_points"].append((round(x_orig, 2), round(y_orig, 2)))
            
        return data_dict, pixel_dict
        
    def _collect_points(self, series_name: str) -> List[Tuple[int, int]]:
        """
        Collect pixel points for a series via mouse clicks.
        
        Args:
            series_name: Name of the series being labeled
            
        Returns:
            List of (x, y) pixel coordinate tuples (in display scale)
        """
        clicked_points = []
        
        def mouse_callback(event, x, y, flags, param):
            if event == 1:  # cv2.EVENT_LBUTTONDOWN = 1
                clicked_points.append((x, y))
                self.image_display.draw_point((x, y), self.POINT_COLOR)
                
                # Show converted coordinates
                data_x, data_y = self.converter.pixel_to_data((x, y))
                print(f"Clicked point: ({x}, {y}) → Coordinates: ({data_x:.2f}, {data_y:.2f})")
                
        self.image_display.set_mouse_callback(mouse_callback)
        self.dialog_manager.show_info(
            "Data Points",
            f"Click points for series '{series_name}'.\n"
            "Press 'u' to undo last point, ESC when done."
        )
        
        # Event loop for point collection
        while True:
            key = self.image_display.wait_for_key()
            
            if key == 27:  # ESC - finish
                break
            elif key == ord('u') and clicked_points:  # Undo
                clicked_points.pop()
                self.image_display.reload()
                # Redraw remaining points
                for pt in clicked_points:
                    self.image_display.draw_point(pt, self.POINT_COLOR)
                    
        return clicked_points
