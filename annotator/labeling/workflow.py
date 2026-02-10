"""
Workflow orchestration for the scatter plot labeling tool.
"""

import cv2
import json
from pathlib import Path
from typing import Optional

from display.dialogs import DialogManager
from display.image_display import ImageDisplay
from calibration.axis_calibrator import AxisCalibrator
from labeling.series_labeler import SeriesLabeler
from utils.file_utils import get_image_files, load_json, save_json


class LabelingWorkflow:
    """Orchestrates the complete labeling workflow for scatter plot images."""
    
    def __init__(
        self,
        image_folder: Path,
        json_save_path: Optional[Path] = None,
        pixel_save_path: Optional[Path] = None,
        start_image: Optional[str] = None
    ):
        """
        Initialize the labeling workflow.
        
        Args:
            image_folder: Path to folder containing images to annotate
            json_save_path: Path to save data coordinate annotations
            pixel_save_path: Path to save pixel coordinate annotations
            start_image: Optional image filename to start from (skips earlier images)
        """
        self.image_folder = Path(image_folder)
        self.json_save_path = json_save_path or self.image_folder / "annotations.json"
        self.pixel_save_path = pixel_save_path or self.image_folder / "pixel_coordinates.json"
        self.start_image = start_image
        
        # Load existing results
        self.results = load_json(self.json_save_path)
        self.pixel_results = load_json(self.pixel_save_path)
        
        # Initialize UI managers
        self.dialog_manager = DialogManager()
        self.image_display = ImageDisplay(window_name="Scatter Plot Labeler", max_height=900)
        
        # Track progress
        self.last_saved_image = None
        self.skip_until_start = bool(start_image)
        
    def run(self):
        """Run the main labeling workflow."""
        image_files = get_image_files(self.image_folder)
        print(f"[Processing {len(image_files)} images]")
        
        try:
            for image_file in image_files:
                if self._should_skip_image(image_file):
                    print(f"Skipping image: {image_file}")
                    continue
                    
                self._process_image(image_file)
                
        except KeyboardInterrupt:
            self._handle_interruption()
        finally:
            cv2.destroyAllWindows()
            
    def _should_skip_image(self, image_file: str) -> bool:
        """Check if image should be skipped based on start_image setting."""
        if self.skip_until_start and image_file != self.start_image:
            return True
        self.skip_until_start = False
        return False
        
    def _process_image(self, image_file: str):
        """Process a single image through the complete labeling workflow."""
        print(f"\nCurrent image: {image_file}")
        
        # Load and display image
        image_path = self.image_folder / image_file
        if not self.image_display.load_image(image_path):
            print(f"Cannot read image: {image_file}")
            return
            
        # Initialize result containers
        if image_file not in self.results:
            self.results[image_file] = {}
            self.pixel_results[image_file] = {}
            
        # Step 1: Calibrate axes
        calibrator = AxisCalibrator(
            image_display=self.image_display,
            dialog_manager=self.dialog_manager
        )
        reference = calibrator.calibrate()
        self.pixel_results[image_file]["reference"] = reference
        
        # Step 2: Get axis names (for use during this session, not saved)
        axis_names = self._get_axis_names(image_file)
        
        # Step 3: Label series
        series_labeler = SeriesLabeler(
            image_display=self.image_display,
            dialog_manager=self.dialog_manager,
            reference=reference,
            axis_names=axis_names
        )
        
        series_data, series_pixels = series_labeler.label_all_series()
        
        # Store results (axis_names NOT stored in JSON)
        self.results[image_file].update(series_data)
        if "series" not in self.pixel_results[image_file]:
            self.pixel_results[image_file]["series"] = {}
        self.pixel_results[image_file]["series"].update(series_pixels)
        
        # Save after each image
        self._save_results(image_file)
        
    def _get_axis_names(self, image_file: str) -> dict:
        """Get or prompt for axis names (not saved to JSON)."""
        # Check if we already asked in this session (stored temporarily)
        if hasattr(self, '_temp_axis_names') and image_file in self._temp_axis_names:
            return self._temp_axis_names[image_file]
            
        x_name = self.dialog_manager.ask_string(
            "Axis Name",
            "Enter X axis name (applied to all series)"
        )
        y_name = self.dialog_manager.ask_string(
            "Axis Name",
            "Enter Y axis name (applied to all series)"
        )
        
        # Store temporarily for this session only
        if not hasattr(self, '_temp_axis_names'):
            self._temp_axis_names = {}
        self._temp_axis_names[image_file] = {"x": x_name, "y": y_name}
        
        return {"x": x_name, "y": y_name}
        
    def _save_results(self, image_file: str):
        """Save results to JSON files."""
        save_json(self.results, self.json_save_path)
        save_json(self.pixel_results, self.pixel_save_path)
        self.last_saved_image = image_file
        print(f"[Saved up to {image_file}]")
        
    def _handle_interruption(self):
        """Handle keyboard interrupt gracefully."""
        print("\nExecution interrupted")
        if self.last_saved_image:
            print(f"Annotations saved up to image: {self.last_saved_image}")
        else:
            print("No image annotations saved before interruption.")
