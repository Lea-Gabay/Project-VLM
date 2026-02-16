# Annotator

A Python tool for generating synthetic annotated figures with configurable plot characteristics, markers, styles, and data series.

## Quick Start

```bash
cd chart_generator

python main.py
```

That's it! The script will generate synthetic figures based on your configurations.

## Project Structure

```
chart_generator/
├── main.py                    # Entry point - run with 'python main.py'
├── configurations.py          # Configuration dictionary with all plot parameters
├── utils/
│   ├── labelsandtext_utils.py # Axis labels and text generation logic
│   ├── math_utils.py          # Mathematical utilities for data generation
│   ├── objects_utils.py       # Object placement and handling
│   ├── others_utils.py        # Miscellaneous utility functions
│   ├── path_utils.py          # File path and JSON handling
│   ├── plots_utils.py         # Plot creation and rendering
│   ├── style_utils.py         # Visual styling (fonts, markers, colors)
│   └── verification_utils.py  # Data validation and verification
└── README.md
```

## Configuration

All generation parameters are defined in `configurations.py`. Key settings include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `num_images` | Total number of synthetic figures to generate | `1820` |
| `width_range` | Range of plot widths (inches) | `(10, 15)` |
| `height_ratio_range` | Range for height-to-width ratios | `(0.6, 1.7)` |
| `num_series_range` | Number of data series per plot | `(2, 10)` |
| `num_points_range` | Number of points per series | `(5, 30)` |
| `marker_sizes` | Available marker sizes (points) | `[80, 100, 120, ...]` |
| `letter_sizes` | Available font sizes | `[14, 16, 18, ...]` |
| `all_markers` | Available marker styles | `["o", "s", "x", "D", "^", ...]` |
| `all_styles` | Available line styles | `['-', '--', '-.', ':']` |
| `max_perc_overlap` | Maximum allowed overlap between elements (%) | `40` |
| `labels_json` | Path to labels/metadata JSON file | `Resources/processed_real_labels.json` |
| `output_dir` | Directory for generated figures | `synthetic_figures_simple_w_range` |

### Randomization

The script uses a fixed random seed for reproducibility:

```python
SEED = 5  # Set to any number for consistent results
np.random.seed(SEED)
random.seed(SEED)
```

Change the `SEED` value to generate different variations of plots.

## Features

### Plot Customization

The generator supports various plot characteristics:

- **Data Series**: 2-10 series per plot with customizable markers and colors
- **Trend Lines**: Linear, quadratic, cubic, logarithmic, or spline fitting
- **Error Bars**: Optional error bar display
- **Grid Lines**: Toggleable grid overlay
- **Markers**: 9 different marker styles with customizable sizes
- **Line Styles**: 4 different line styles (solid, dashed, dash-dot, dotted)
- **Legends**: Configurable legend display
- **Annotations**: Optional text notes and labels

### Data Generation

- Configurable axis ranges (x_min, x_max, y_min, y_max)
- Realistic axis labels from JSON metadata
- Multiple data point generation strategies
- Overlap detection and prevention

## Dependencies

The project requires:

- **matplotlib** - Plot generation and styling
- **numpy** - Numerical computations
- **scipy** - Scientific computing tools
- **scikit-learn** - Machine learning utilities
- **pillow** - Image processing
- **Python 3.8+** - Standard library

Install dependencies:

```bash
pip install numpy scipy scikit-learn matplotlib pillow
```

## Module Reference

### `labelsandtext_utils.py`
Handles axis label generation and text positioning. Loads labels from JSON and assigns them to plots.

**Key functions:**
- `labels()` - Extract and assign labels for axes

### `math_utils.py`
Mathematical utilities for data generation and transformations.

**Note:** for the points generation, different functions were considered, and the plotting function can handle all these functions with minimal adjustments. Namely, using the function "points_generator_lit_based", this functiom generate points based on the typical trends found in catalysis according to previous studies "Extracting kinetic information in catalysis: an automated tool for the exploration of small data", P. S. F. Mendes, J. React. Chem. Eng, 2022, 7, 142-155. 

Some of the functions receive a range of x and y, and generate points only on this range for realistic output, e.g., the y being a percentage and having points between -1000 and -200.

### `style_utils.py`
Visual styling utilities, including font size selection and color management.

**Key functions:**
- `choose_font_size()` - Select a random font size from available options

### `path_utils.py`
File system and JSON handling utilities.

**Key functions:**
- `json_load()` - Load JSON configuration files

### `plots_utils.py`
Core plotting functions for creating and customizing matplotlib figures.

### `objects_utils.py`
Utilities for managing plot objects (markers, lines, annotations).

### `verification_utils.py`
Data validation and consistency checking functions.

### `others_utils.py`
Additional utility functions for general-purpose tasks.

## Output

Generated figures are saved to the directory specified in `configurations.py` (default: `synthetic_figures_simple_w_range/`).

Each generated image includes:
- Random plot composition from configuration ranges
- Realistic scientific data with proper axis labels
- Varied visual styles for dataset diversity
- Metadata embedded in filenames or separate JSON logs

## Customization Examples

### Generate fewer images
Edit `configurations.py`:
```python
configs['num_images'] = 500  # Instead of 1820
```

### Change output directory
```python
configs['output_dir'] = "my_synthetic_figures"
```

### Modify marker styles
```python
configs['all_markers'] = ["o", "s", "D"]  # Only circles, squares, diamonds
```

### Adjust overlap tolerance
```python
configs['max_perc_overlap'] = 20  # More strict overlap prevention
```

## Notes

- Figures are generated with randomized characteristics within the defined ranges
- The fixed seed ensures reproducible results for testing and validation
- Labels are sourced from `Resources/processed_real_labels.json` for realistic axis names and axes limits, which came from the annotated images.
- Labels can also be sourced from `Resources/merged_catalysis.json`, where typical catalysis terms, expression terms, symbols, greek symbols, units, molecular names, reaction mechanisms, reaction types, and descriptors were asked to different LLMs and aggregated into a single JSON file.
- All numerical ranges are inclusive
