# Literature charts annotator

A GUI-based tool for annotating scatter plots with precise coordinate mapping. This tool helps to annotate all literature charts by calibrating axes and clicking on data points.

## Features

- **Axis Calibration**: Define reference points to map pixel coordinates to real data values
- **Multiple Series**: Label multiple data series in a single plot
- **Interactive UI**: Click-based point selection with undo functionality
- **Dual Output**: Saves both pixel coordinates and converted data coordinates
- **Resume Capability**: Skip to a specific image to resume interrupted work
- **Auto-resize**: Automatically resizes large images for better visibility
- **Scale Correction**: Automatically converts display coordinates to original image coordinates for accurate pixel tracking
- **Centered Display**: Image window automatically centers on screen for comfortable viewing

## Installation

### Requirements

- Python 3.7+
- OpenCV
- NumPy
- tkinter (usually comes with Python)

Install dependencies:

```bash
pip install opencv-python numpy
```

## Project Structure

```
scatter_plot_labeler/
├── scatter_plot_labeler.py       # Main entry point
├── labeling/
│   ├── __init__.py
│   ├── workflow.py               # Main workflow orchestration
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── dialogs.py           # Tkinter dialog management
│   │   └── image_display.py     # OpenCV image display
│   ├── calibration/
│   │   ├── __init__.py
│   │   ├── axis_calibrator.py   # Axis calibration logic
│   │   └── coordinate_converter.py  # Pixel-to-data conversion
│   ├── labeling/
│   │   ├── __init__.py
│   │   └── series_labeler.py    # Series point collection
│   └── utils/
│       ├── __init__.py
│       └── file_utils.py        # File I/O utilities
└── README.md
```

## Usage

### Basic Usage

```bash

git clone https://github.com/Lea-Gabay/Project-VLM.git
cd Project-VLM/annotator
python scatter_plot_labeler.py --image_folder ./plots
```

### Advanced Options

```bash
python scatter_plot_labeler.py \
    --image_folder ./plots \
    --json_save_path ./output/annotations.json \
    --pixel_save_path ./output/pixels.json \
    --start_image plot_005.png
```

### Arguments

- `--image_folder` (required): Folder containing scatter plot images to annotate
- `--json_save_path` (optional): Path to save data coordinate annotations (default: `<image_folder>/annotations.json`)
- `--pixel_save_path` (optional): Path to save pixel coordinate annotations (default: `<image_folder>/pixel_coordinates.json`)
- `--start_image` (optional): Image filename to start from (skips earlier images, useful for resuming)

## Workflow

### 1. Axis Calibration

For each image, you'll calibrate both axes:

**X Axis:**
1. Click 2 points on the X axis (left to right)

<p align="center">
  <img
    src="https://github.com/user-attachments/assets/d2cb32fc-ed3c-41ac-a599-ef0c1d271129"
    alt="GUI annotation interface"
    width="200"
  />
</p>

3. Enter the real data values for each point

<p align="center">
  <img
      src="https://github.com/user-attachments/assets/00a426c5-2395-4d69-af0b-517379063c86" 
      alt="GUI annotation interface"
      width="200"
  />
</p>

**Y Axis:**
1. Click 2 points on the Y axis (bottom to top)
<p align="center">
  <img
    src="https://github.com/user-attachments/assets/2896071c-fe55-472a-9ce8-80aef9b770ac"
    alt="GUI annotation interface"
    width="200"
  />
</p>

2. Enter the real data values for each point
<p align="center">
  <img
    src="https://github.com/user-attachments/assets/e946f2fc-1d3f-4e46-8479-bfb12b8883ae" 
    alt="GUI annotation interface"
    width="200"
  />
</p>

### 2. Axis Names

Enter the names for X and Y axes (e.g., "Temperature", "Pressure")
<p align="center">
  <img
    src="https://github.com/user-attachments/assets/db1efcd1-f006-4257-a8ae-3b40457844ec"
    alt="GUI annotation interface"
    width="200"
  />
</p>

### 3. Series Labeling

For each data series in the plot:
1. Enter a series name (or Cancel to finish)

<p align="center">
  <img
    src="https://github.com/user-attachments/assets/dc987d85-bb26-4414-8817-caab993e35e3"
    alt="GUI annotation interface"
    width="300"
  />
</p>

2. Click on each data point in the series
<p align="center">
  <img
    src="https://github.com/user-attachments/assets/a92d000e-d213-4e74-8f17-713eff263314"
    alt="GUI annotation interface"
    width="300"
  />
</p>

3. Press `u` to undo the last point
4. Press `ESC` when done with the series

Repeat for all series, then press Cancel when all series are labeled.

### 4. Auto-Save

Results are automatically saved after each image is completed.

## Keyboard Controls

- **ESC**: 
  - During axis calibration: Undo last reference point
  - During series labeling: Finish current series
- **u**: Undo last point (during series labeling)
- **Ctrl+C**: Stop the program (progress is saved)

## Output Format

### Data Coordinates (`annotations.json`)

```json
{
  "plot1.png": {
    "Series 1": {
      "x axis title": [x_1, x_2, x_3, ...],
      "y axis title": [y_1, y_2, y_3, ...]
    },
    "Series 2": {
      "x axis title": [x_1, x_2, x_3, ...],
      "y axis title": [y_1, y_2, y_3, ...]
    }
  }
}
```

### Pixel Coordinates (`pixel_coordinates.json`)

```json
{
  "plot1.png": {
    "reference": {
      "x_pixels": [[px_a, py_a], [px_b, py_a]],
      "x_data": [x_a, x_b],
      "y_pixels": [[px_a, py_a], [px_a, py_b]]],
      "y_data": [y_a, y_b]
    },
    "series": {
      "Series 1": {
        "pixel_points": [[px_1, py_1], [px_2, py_2], [px_3, py_3]]
      }
    }
  }
}
```

## Tips

1. **Choose Clear Reference Points**: Select axis tick marks or grid intersections for calibration
2. **Work Systematically**: Label series in a consistent order across images
3. **Use Start Image**: If interrupted, use `--start_image` to resume from where you left off
4. **Check Coordinates**: The terminal displays converted coordinates as you click points
5. **Undo Liberally**: Don't hesitate to use `u` or `ESC` to fix mistakes

## Troubleshooting

### Image Not Displaying

- Check that the image file is valid and not corrupted
- Supported formats: PNG, JPG, JPEG, TIFF, BMP

### Dialog Not Appearing

- Make sure tkinter is installed (`python -m tkinter` should open a test window)
- On Linux, you may need: `sudo apt-get install python3-tk`

### Coordinate Conversion Issues

- Ensure reference points are selected accurately
- Verify that data values entered match the axis labels
- Check that reference points span a significant portion of the axis
  
### Future Updates

- [ ] Handling 3 axes
- [ ] Handling log scale

