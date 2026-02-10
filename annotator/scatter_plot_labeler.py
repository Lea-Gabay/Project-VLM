#!/usr/bin/env python3
"""
Scatter Plot Labeling Tool

A GUI-based tool for annotating scatter plots with precise coordinate mapping.
Supports axis calibration, multiple series, and exports both pixel and data coordinates.

Usage:
    python scatter_plot_labeler.py --image_folder ./plots --json_save_path ./annotations.json

Press Ctrl+C to stop - all labeled images will be saved.
"""

import argparse
from pathlib import Path
from labeling.workflow import LabelingWorkflow


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="GUI-based scatter plot annotation tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --image_folder ./plots
  %(prog)s --image_folder ./plots --start_image plot1.png
  %(prog)s --image_folder ./data --json_save_path ./output/labels.json
        """
    )

    parser.add_argument(
        "--image_folder",
        type=Path,
        required=True,
        help="Folder containing images to annotate"
    )

    parser.add_argument(
        "--json_save_path",
        type=Path,
        default=None,
        help="Path to save data coordinate annotations (default: <image_folder>/annotations.json)"
    )

    parser.add_argument(
        "--pixel_save_path",
        type=Path,
        default=None,
        help="Path to save pixel coordinate annotations (default: <image_folder>/pixel_coordinates.json)"
    )

    parser.add_argument(
        "--start_image",
        type=str,
        default=None,
        help="Image filename to start annotation from (skips earlier images)"
    )

    return parser.parse_args()


def main():
    """Main entry point for the scatter plot labeling tool."""
    args = parse_arguments()
    
    # Initialize workflow with parsed arguments
    workflow = LabelingWorkflow(
        image_folder=args.image_folder,
        json_save_path=args.json_save_path,
        pixel_save_path=args.pixel_save_path,
        start_image=args.start_image
    )
    
    # Run the labeling process
    workflow.run()


if __name__ == "__main__":
    main()
