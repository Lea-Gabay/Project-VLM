"""
File utility functions for the labeling tool.
"""

import os
import json
from pathlib import Path
from typing import Dict, List


def get_image_files(folder: Path) -> List[str]:
    """
    Get all image files from a folder.
    
    Args:
        folder: Path to the folder
        
    Returns:
        List of image filenames
    """
    supported_extensions = ('.png', '.jpg', '.jpeg', '.tiff', '.bmp')
    
    image_files = [
        f for f in os.listdir(folder)
        if f.lower().endswith(supported_extensions)
    ]
    
    return sorted(image_files)


def load_json(path: Path) -> Dict:
    """
    Load JSON data from file.
    
    Args:
        path: Path to JSON file
        
    Returns:
        Dictionary containing JSON data, or empty dict if file doesn't exist
    """
    if path.exists():
        with open(path, 'r') as f:
            return json.load(f)
    return {}


def save_json(data: Dict, path: Path):
    """
    Save data to JSON file.
    
    Args:
        data: Dictionary to save
        path: Path to save JSON file
    """
    # Create parent directory if it doesn't exist
    path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
