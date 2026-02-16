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
| `objects` | Directory to sub-figures (figures from the real dataset) | `Respurces/Objects` |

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

### configs_utils.py
Configuration management and series data generation.

**Key functions:**
- `generate_series_data(configs)` - Generate randomized plot characteristics and return a configuration dictionary with all parameters for a single figure, including number of series, points, markers, font sizes, trend line settings, legend configuration, and axis ranges loaded from JSON labels.

**Key parameters managed:**
- Trend line type selection (linear, quadratic, cubic, logarithmic, spline)
- Error bar configuration
- Grid display settings
- Legend and annotation options
- Font and marker size selection
- Plot letter annotations

---

### math_utils.py
Mathematical utilities for data generation and transformations.

**Key functions:**
- `generate_trend_points(n_points, order, x_range, noise_level, outlier_prob)` - Generate synthetic data with polynomial trends, Gaussian noise, and random outliers
- `generate_trend_points_rescaled(n_points, order, x_range, y_range, noise_level, outlier_prob)` - Generate trend data and rescale both x and y to specified ranges while maintaining trend characteristics
- `generate_trend_points2(n_points, x2, x_min, trend_type, y_min, y_max, max_attempts)` - Generate data for multiple trend types (linear, quadratic, cubic, logarithmic, spline) with automatic rescaling to respect y-axis bounds
- `generate_trend_points3(n_points, x2, trend_type, n_knots, x_values)` - Generate synthetic trend data with optional predefined x-values and spline interpolation
- `rescale(arr, new_min, new_max)` - Linearly rescale an array to a new range
- `order()` - Randomly select polynomial order (1, 2, or 3)
- `generate_error_bars_percent(y)` - Generate symmetric error bars as a percentage of y-values
- `overlap_calc(ax, eps_overlap)` - Calculate percentage of overlapping points in scatter plots using normalized coordinates and nearest neighbor analysis
- `auto_scale(x_vals, y_vals, lim_ratio)` - Determine optimal axis scaling (linear or logarithmic) based on data range ratios
- `inside_norm(mean, sd, low, high)` - Generate random numbers from a truncated normal distribution
- `inside_log_norm(s, loc, scale, low, high)` - Generate random numbers from a truncated logarithmic normal distribution

**Note:** Multiple data generation functions are available to support different use cases. The `points_generator_lit_based` function generates points based on typical trends found in catalysis literature (reference: "Extracting kinetic information in catalysis: an automated tool for the exploration of small data", P. S. F. Mendes, J. React. Chem. Eng, 2022, 7, 142-155). Some functions accept x and y ranges to ensure realistic output within specified bounds.

---

### objects_utils.py
Utilities for managing plot objects, including trend lines, annotations, and visual elements.

**Key functions:**
- `add_trend_line(ax, x, coeffs, color, linestyle)` - Draw a polynomial trend line using precomputed coefficients
- `add_trend_line2(ax, x, params, trend_type, color, linestyle)` - Draw smooth trend lines for linear, polynomial, logarithmic, or spline trends using stored parameters
- `add_trend_line_extra(ax, x, y, order, color, linestyle, labels_json, l_size, m_size)` - Add an additional trend line with a legend label loaded from JSON metadata
- `add_center_rectangle(ax, width_fraction, color, alpha)` - Add a centered rectangle overlay to the plot in normalized axis coordinates
- `add_vertical_lines(ax, x_positions, color, linestyle, linewidth)` - Draw vertical lines spanning the full height of the plot
- `object_choice(pasta, extensions)` - Randomly select an image file from a directory (supports .png, .jpg, .tiff)
- `if_plot_letters(plot_letters, l_size, ax)` - Optionally add a plot letter (A, B, C, etc.) to the figure
- `if_rectangle(if_rectangle, ax)` - Optionally add a centered rectangle with random styling
- `if_line(if_line, ax)` - Optionally add a vertical line to the plot

---

### style_utils.py
Visual styling utilities for colors, markers, fonts, and plot appearance.

**Key functions:**
- `random_color(mode)` - Generate random colors in specified modes: "color" (random RGB), "bw" (black), or "gray" (random grayscale)
- `choose_marker(all_markers, used_markers, color_mode, same_markers, marker_style)` - Select a marker style with optional constraints (e.g., avoid duplicates, restrict by color mode)
- `adaptive_marker_scale(marker_size)` - Automatically adjust legend marker scale based on scatter marker size
- `choose_linestyle(all_styles)` - Choose a random line style from available options (solid, dashed, dash-dot, dotted)
- `choose_font_size(letter_sizes)` - Select a random font size from a predefined list
- `fig_size(configs)` - Generate a figure with random dimensions within configured ranges, including optional spine visibility
- `grid(if_grid, ax)` - Toggle grid display with optional major/minor selection
- `fullboxareaplot(full_box_area_plot, ax)` - Control plot spine visibility for full or minimal box appearance
- `color(color_value)` - Convert color values (RGB tuples, arrays) to hex color strings

---

### path_utils.py
File system and JSON handling utilities for data I/O operations.

**Key functions:**
- `json_load(path)` - Load JSON configuration and data files with UTF-8 encoding
- `ensure_dir(path)` - Create a directory if it doesn't already exist
- `save_json(data, path)` - Save data to a JSON file with proper directory creation and UTF-8 encoding
- `safe_json_value(o)` - Convert non-serializable objects (NumPy types, arrays, etc.) to native Python types for JSON compatibility
- `save_json_outputs(output_dir, points_data, params_data)` - Save point coordinates and generation parameters to separate JSON files (all_points.json and all_parameters.json)
- `finalize_and_save_figure(fig, ax, output_path, configs, objects_dir, if_grid)` - Verify text overlap, optionally add background images, and save the final figure in TIFF format
- `load_as_png(img_path)` - Load and convert an image to PNG format in a temporary file

---

### plots_utils.py
Core plotting functions for creating and customizing scatter plots with trends and annotations.

**Key functions:**
- `plot_single_series(ax, serie_name, n_points_bg, configs, n_series, s_idx, same_markers, series_names_list, m_size, if_trend_line, same_trend_line, linestyle_marker_color, if_notes, color_mode, if_error_bars, used_markers, l_size, trend_type, fill_marker, same_n_pts, x_min, x_max, y_min, y_max)` - Create a scatter plot for a single data series with customizable markers, colors, error bars, and optional trend lines. Returns series metadata including point coordinates, marker style, and color.
- `generate_scatter_images(configs)` - Main orchestration function that generates multiple synthetic scatter plots by iteratively: creating random figure sizes, loading axis labels from JSON, generating multiple data series with configurable trends, checking for visual overlaps and text collisions, optionally adding background images, and saving both the PNG/TIFF figure and metadata (points and parameters) to JSON files. Returns dictionaries containing all generated data and parameters.

---

### verification_utils.py
Data validation and visual verification utilities for quality assurance.

**Key functions:**
- `find_largest_white_rect_and_paste(fig, ax, img_path, white_threshold, debug, output_path)` - Detect the largest fully white rectangle on the canvas, paste an image there (avoiding top and right edges), and save the result. Uses connected component analysis and histogram of oriented gradients to find optimal placement.
- `verify_text_overlap(fig, ax, point_margin)` - Detect overlaps between text elements (legends, labels, annotations) and between text and scatter points. Returns True if no overlaps are detected, False otherwise. Uses bounding box collision detection in pixel coordinates.

---

### others_utils.py
Miscellaneous utility functions for data processing and transformation.

**Key functions:**
- `process_labels(json_data)` - Parse and reorganize JSON label data from real annotated images into a standardized format. Extracts series names, axis names, and data ranges (x_min, x_max, y_min, y_max) for each image.
- `main()` - Example script demonstrating how to load raw label data, process it, and save the results for use in synthetic figure generation.

---

### labelsandtext_utils.py (referenced but not provided)
Handles axis label generation and text positioning. Loads labels from JSON metadata and assigns them to plots.

**Key functions (inferred from usage):**
- `labels(catalysis_json, n_series)` - Extract and assign realistic axis labels and series names from JSON metadata, along with appropriate axis ranges
- `generate_plot_labels(catalysis_json, n_series, n_axes)` - Generate human-readable labels for data series and axes
- `format_equation(params)` - Format trend equation for display as annotations
- `random_plot_letter()` - Generate a random plot letter (A, B, C, etc.) for subplot identification
- `handle_legend_or_labels(ax, fig, l_size, m_size, show_box_legend)` - Configure legend display and positioning

## Output

Generated figures are saved to the directory specified in `configurations.py` (default: `synthetic_figures_simple_w_range/`).

Each generated image includes:
- Random plot composition from configuration ranges
- Realistic scientific data with proper axis labels
- Varied visual styles for dataset diversity
- Metadata embedded in filenames or separate JSON logs

Output files:
- **Images**: Saved in TIFF format with filename pattern `scatter_N.png`/`scatter_N.tiff`
- **Points Data**: `all_points.json` - Contains x,y coordinates for all data series in each generated figure
- **Parameters Data**: `all_parameters.json` - Contains complete metadata about plot generation parameters for each figure

## Notes

- Figures are generated with randomized characteristics within the defined ranges
- The fixed seed ensures reproducible results for testing and validation
- Labels are sourced from `Resources/processed_real_labels.json` for realistic axis names and axes limits, which came from the annotated images
- Labels can also be sourced from `Resources/merged_catalysis.json`, where typical catalysis terms, expression terms, symbols, greek symbols, units, molecular names, reaction mechanisms, reaction types, and descriptors were aggregated from multiple LLMs
- All numerical ranges are inclusive

## Examples

Three dataset examples are provided, demonstrating different configurations and generation strategies.
# Example 1: Simple with Width Range

## Configuration

| Parameter | Value |
|------------|--------|
| **Function Name** | `generate_trend_points_rescaled` |
| **Output Directory** | `synthetic_figures_simple_w_range` |
| **Number of Images** | 1820 |
| **Width (inches)** | 10–15 |
| **Height Ratio** | 0.6–1.7 |
| **Number of Series** | 2–10 |
| **Points per Series** | 5–30 |
| **Marker Sizes** | 80, 100, 120, 140, 160, 180, 200, 220, 240, 260 |
| **Font Sizes** | 14, 16, 18, 20, 22, 24 |
| **Available Markers** | `o`, `s`, `x`, `D`, `^`, `v`, `*`, `h` |
| **Line Styles** | `-`, `--`, `-.`, `:` |
| **Maximum Allowed Overlap** | 40% |
| **Overlap (all_aligned)** | Uniform: True/False (70%–30%) |
| **Extra Lines (extra_trend_line)** | Bernoulli: p = 0 (never) |
| **Marker Fill (fill_marker)** | Uniform: True/False (80%–20%) |
| **Full Box (full_box_area_plot)** | Uniform: True/False (50%–50%) |
| **Error Bars (if_error_bars)** | Uniform: True/False (15%–85%) |
| **Grid (if_grid)** | Bernoulli: p = 0.05 (5%) |
| **Vertical Lines (if_line)** | Bernoulli: p = 0 (never) |
| **Notes (if_notes)** | Bernoulli: p = 0.1 (10%) |
| **Rectangle (if_rectangle)** | Bernoulli: p = 0 (never) |
| **Plot Letters (plot_letters)** | Uniform: True/False (50%–50%) |
| **Same Markers (same_markers)** | Uniform: True/False (20%–80%) |
| **Same Number of Points (same_n_pts)** | Uniform: True/False (70%–30%) |
| **Same Trend Line (same_trend_line)** | Uniform: True/False (50%–50%) |
| **Show Legend (show_box_legend)** | Bernoulli: p = 1 (always) |
| **Trend Type** | - |
| **Series Distribution** | Continuous Uniform: [2, 10] |
| **Points Distribution** | Continuous Uniform: [5, 30] |
| **Distribution Types** | Uniform (no theoretical distributions) |
| **Label Source** | `Resources/processed_real_labels.json` |

---

## Data Generation Process

The synthetic data is generated as follows:

```math
x_{norm} \sim U(0, 1)
```

```math
y_{poly} = \sum_i c_i x^i \quad \text{where } c_i \sim U(-1, 1)
```

```math
y_{noise} \sim \mathcal{N}(0, \sigma^2), \quad \sigma = 5
```

With outliers:

```math
y_{outlier} = y + U(-3\sigma, 3\sigma) \quad \text{with probability } 0.1
```

Rescaling:

```math
x_{rescaled} = \text{rescale}(x_{norm}, x_{min}, x_{max})
```

```math
y_{rescaled} = \text{rescale}(y, y_{min}, y_{max})
```
---

# Example 2: Simple Standard

## Configuration

| Parameter | Value |
|------------|--------|
| **Function Name** | `generate_trend_points` |
| **Output Directory** | `synthetic_figures_simple` |
| **Number of Images** | 1820 |
| **Width (inches)** | 10–15 |
| **Height Ratio** | 0.6–1.7 |
| **Number of Series** | 2–10 |
| **Points per Series** | 5–55 |
| **Marker Sizes** | 80, 100, 120, 140, 160, 180, 200, 220, 240, 260 |
| **Font Sizes** | 14, 16, 18, 20, 22, 24 |
| **Available Markers** | `o`, `s`, `x`, `D`, `^`, `v`, `*`, `h` |
| **Line Styles** | `-`, `--`, `-.`, `:` |
| **Maximum Allowed Overlap** | 60% |
| **Overlap (all_aligned)** | Uniform: True/False (50%–50%) |
| **Extra Lines (extra_trend_line)** | Bernoulli: p = 0 (never) |
| **Marker Fill (fill_marker)** | Uniform: True/False (50%–50%) |
| **Full Box (full_box_area_plot)** | Uniform: True/False (50%–50%) |
| **Error Bars (if_error_bars)** | Uniform: True/False (50%–50%) |
| **Grid (if_grid)** | Bernoulli: p = 0.05 (5%) |
| **Vertical Lines (if_line)** | Bernoulli: p = 0 (never) |
| **Notes (if_notes)** | Bernoulli: p = 0.1 (10%) |
| **Rectangle (if_rectangle)** | Bernoulli: p = 0 (never) |
| **Plot Letters (plot_letters)** | Uniform: True/False (50%–50%) |
| **Same Markers (same_markers)** | Uniform: True/False (50%–50%) |
| **Same Number of Points (same_n_pts)** | Uniform: True/False (50%–50%) |
| **Same Trend Line (same_trend_line)** | Uniform: True/False (50%–50%) |
| **Show Legend (show_box_legend)** | Bernoulli: p = 1 (always) |
| **Trend Type** | `linear`, `quadratic`, `cubic`, `log`, `spline` (uniform) |
| **Series Distribution** | Continuous Uniform: [2, 10] |
| **Points Distribution** | Continuous Uniform: [5, 55] |
| **Distribution Types** | Uniform (no theoretical distributions) |
| **Label Source** | `Resources/processed_real_labels.json` |

---

## Data Generation Process

```math
x \sim U(x_{min}, x_{max})
```

```math
y_{poly} = \sum_i c_i x^i \quad \text{where } c_i \sim U(-1, 1)
```

```math
y_{noise} \sim \mathcal{N}(0, \sigma^2), \quad \sigma = 5
```

Outliers:

```math
y_{outlier} = y + U(-3\sigma, 3\sigma) \quad \text{with probability } 0.1
```

---

# Example 3: Catalysis + LoRA Test

## Configuration

| Parameter | Value |
|------------|--------|
| **Function Name** | `generate_trend_points3` |
| **Output Directory** | `synthetic_figures_lora_test_1` |
| **Number of Images** | 1820 |
| **Width (inches)** | 10–15 |
| **Height Ratio** | 0.699–3.2 |
| **Number of Series** | 1–9 |
| **Points per Series** | 3–35 |
| **Marker Sizes** | 80, 100, 120, 140, 160, 180, 200, 220, 240, 260 |
| **Font Sizes** | 12, 14, 16, 18, 20, 22, 24 |
| **Available Markers** | `o`, `s`, `x`, `D`, `^`, `v`, `*`, `h` |
| **Line Styles** | `-`, `--`, `-.`, `:` |
| **Maximum Allowed Overlap** | 40% |
| **Overlap (all_aligned)** | Uniform: True/False (50%–50%) |
| **Extra Lines (extra_trend_line)** | Bernoulli: p = 0 (never) |
| **Marker Fill (fill_marker)** | Uniform: True/False (50%–50%) |
| **Full Box (full_box_area_plot)** | Uniform: True/False (50%–50%) |
| **Error Bars (if_error_bars)** | Uniform: True/False (50%–50%) |
| **Grid (if_grid)** | Uniform: True/False (50%–50%) |
| **Vertical Lines (if_line)** | Uniform: True/False (50%–50%) |
| **Notes (if_notes)** | Uniform: True/False (50%–50%) |
| **Rectangle (if_rectangle)** | Uniform: True/False (50%–50%) |
| **Plot Letters (plot_letters)** | Uniform: True/False (50%–50%) |
| **Same Markers (same_markers)** | Uniform: True/False (50%–50%) |
| **Same Number of Points (same_n_pts)** | Uniform: True/False (50%–50%) |
| **Same Trend Line (same_trend_line)** | Uniform: True/False (50%–50%) |
| **Show Legend (show_box_legend)** | Uniform: True/False (50%–50%) |
| **Trend Type** | `linear`, `quadratic`, `cubic`, `log`, `spline` (uniform) |
| **Series Distribution** | Truncated Normal: N(μ = 3.29, σ = 1.52), [1, 9] |
| **Points Distribution** | Truncated Log-Normal: LogN(s = 0.649, loc = 2.09, scale = 4.2), [3, 35] |
| **Distribution Types** | Log-Normal (points) + Normal (series) |
| **Label Source** | `Resources/merged_catalysis.json` |

---

## Advanced Distribution Parameters

```math
\textbf{Points: } \text{LogN}(s = 0.649,\; loc = 2.09,\; scale = 4.2) \text{ truncated to } [3, 35]
```

```math
\textbf{Series: } \mathcal{N}(\mu = 3.29,\; \sigma = 1.52) \text{ truncated to } [1, 9]
```

---

## Data Generation Process

### Linear
```math
y = a_1 x + a_0
```
```math
a_1 \sim U(0.1, 2.0), \quad a_0 \sim U(0, 10)
```

### Quadratic
```math
y = a_2 x^2 + a_1 x + a_0
```
```math
a_2 \sim U(-0.02, -0.001), \quad a_1 \sim U(0.1, 2.0), \quad a_0 \sim U(0, 10)
```

### Cubic
```math
y = a_3 x^3 + a_2 x^2 + a_1 x + a_0
```
```math
a_3 \sim U(-0.01, 0.01), \quad a_2 \sim U(-0.1, 0.1), \quad a_1 \sim U(0.1, 1.0), \quad a_0 \sim U(0, 5)
```

### Logarithmic
```math
y = a \ln(x) + b
```
```math
a \sim U(0.5, 5.0), \quad b \sim U(0, 10)
```

### Spline
```math
y = \text{CubicSpline}(x_{knots}, y_{knots})
```
```math
y_{knots} \sim U(0, 100)
```

Noise:

```math
y_{noise} \sim \mathcal{N}(0, \sigma^2), \quad \sigma \sim U(0.5, 1.0)
```

# Literature-Based Example

This example was developed based on a statistical analysis of the real dataset. The analysis was conducted using the data provided in data.json together with the associated Python script. These resources were used to estimate the statistical distributions of key dataset features and to generate a synthetic dataset with similar structural properties.

The generated dataset was then quantitatively compared with the original dataset using distribution fitting (based on SSE) and visually inspected through comparative plots.

## 1. Distribution Fitting Results

| Feature                     | Best-Fit Distribution | Parameters                              | SSE            |
|-----------------------------|----------------------|------------------------------------------|----------------|
| Number of Series            | Normal               | μ = 3.37, σ = 1.53                      | 0.745635209    |
| Max Points per Series       | Log-Normal           | s = 0.562, loc = -0.196, scale = 7.81   | 0.009085211    |
| Total Points                | Log-Normal           | s = 0.788, loc = 0.178, scale = 20.7    | 7.37893E-05    |
| Percentage of Overlap       | Gamma                | a = 0.447, scale = 15.9                 | 0.008769583    |
| Original Width              | Normal               | μ = 600, σ = 146                        | 5.40246E-06    |
| Original Height             | Log-Normal           | s ≈ 0                                   | 6.15642E-06    |
| Resolution                  | Normal               | μ = 2.54e+05, σ = 8.57e+04              | 7.58721E-12    |
| Ratio                       | Log-Normal           | s = 0.168, scale = 1.53                 | 1.994798862    |
| Minimum Dimension           | Normal               | μ = 455, σ = 84.8                       | 4.81756E-06    |

## 2. Statistical Characterization of the Original Dataset
<div align="center"> <img src="https://github.com/user-attachments/assets/d7901cb4-e644-4fdc-ae79-c4ad57303f70" width="45%" /> <img src="https://github.com/user-attachments/assets/0201025f-a1c0-4626-9f96-e427a4efc8d8" width="45%" />

Figure 1. Distribution analysis of key structural features of the original dataset.

<br> <img src="https://github.com/user-attachments/assets/74e839e4-e006-46f2-8cbc-3cd6e48b05da" width="45%" /> <img src="https://github.com/user-attachments/assets/aa484bdd-9241-4706-b71a-980a895ee72a" width="45%" />

Figure 2. Fitted probability distributions for dataset attributes.

<br> <img src="https://github.com/user-attachments/assets/702f2ad0-9092-4805-a76c-183a63be64a5" width="45%" /> <img src="https://github.com/user-attachments/assets/497e0071-1f8e-4cbd-920d-54fba7035286" width="45%" />

Figure 3. Goodness-of-fit evaluation and error analysis.

<br> <img src="https://github.com/user-attachments/assets/2269ee5f-1e02-47b3-94bc-d1124b9e1e7d" width="90%" />

Figure 4. Summary visualization of fitted statistical models.

</div>

## 3. Comparison Between Original and Synthetic Datasets

To validate the synthetic data generation process, the distributions of both datasets were compared visually.

<div align="center"> <img src="https://github.com/user-attachments/assets/499400c3-fb06-425d-af2b-444c4193de2f" width="45%" /> <img src="https://github.com/user-attachments/assets/6f72ebf0-581c-4d1e-83a8-d0e44aaa7369" width="45%" />

Figure 5. Trend-line percentage and total points comparison.

<br> <img src="https://github.com/user-attachments/assets/23ebb265-7cb5-4658-bc9b-01eda4264b36" width="45%" /> <img src="https://github.com/user-attachments/assets/69a17f26-cfe5-473e-abd7-27f3b1e828a9" width="45%" />

Figure 6. Scale and resolution comparison.

<br> <img src="https://github.com/user-attachments/assets/2d342c32-ba0c-47c3-b253-db7b60ea5f6d" width="45%" /> <img src="https://github.com/user-attachments/assets/0fc18262-5049-4b7f-b916-fc46c4cec60d" width="45%" />

Figure 7. Ratio and overlap percentage comparison.

</div>
