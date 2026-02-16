import matplotlib.image as mpimg
import matplotlib.patches as patches
import matplotlib.pyplot as plt

import numpy as np
from PIL import Image

import utils.path_utils as p



def find_largest_white_rect_and_paste(fig, ax, img_path, white_threshold = 240, debug = False, output_path=None):
    """
    Find the largest fully white rectangle on the canvas and paste the image there,
    unless it's near the top or the right edge.
    """
    fig.canvas.draw()
    buf = np.array(fig.canvas.buffer_rgba())
    h, w, _ = buf.shape

    gray = buf[..., :3].mean(axis=-1)
    mask = (gray > white_threshold).astype(np.uint8)

    def maximal_rectangle(binary_matrix):
        rows, cols = binary_matrix.shape
        heights = np.zeros(cols, dtype=int)
        max_area = 0
        result = (0, 0, 0, 0)
        for i in range(rows):
            for j in range(cols):
                heights[j] = heights[j] + 1 if binary_matrix[i, j] == 1 else 0
            stack = []
            for k in range(cols + 1):
                h_curr = heights[k] if k < cols else 0
                while stack and h_curr < heights[stack[-1]]:
                    H = heights[stack.pop()]
                    W = k if not stack else k - stack[-1] - 1
                    area = H * W
                    if area > max_area:
                        max_area = area
                        left = stack[-1] + 1 if stack else 0
                        top = i - H + 1
                        result = (top, left, H, W)
                stack.append(k)
        return result

    top, left, rect_h, rect_w = maximal_rectangle(mask)
    print(f"Maior retângulo branco: top={top}, left={left}, h={rect_h}, w={rect_w}")

    if rect_h == 0 or rect_w == 0:
        print("Nenhum espaço branco encontrado.")
        return False



    top_margin = 0.1 * h
    right_margin = 0.1 * w

    too_top = top <= top_margin
    too_right = (left + rect_w) >= (w - right_margin)

    if too_top or too_right:
        print("Image too close to top or right edge in full-box plot — not added.")
        if output_path:
            plt.tight_layout()
            plt.savefig(output_path.replace(".png", ".tiff"), dpi=150, format='tiff')
            print(f"Figura guardada sem imagem → {output_path}")
        return False
    
    img_png = p.load_as_png(img_path)
    img = mpimg.imread(img_png)
    img_h, img_w = img.shape[:2]
    scale_w = rect_w / img_w
    scale_h = rect_h / img_h
    scale = min(scale_w, scale_h)
    target_w = int(img_w * scale)
    target_h = int(img_h * scale)

    paste_x = left + (rect_w - target_w) // 2
    paste_y = top + (rect_h - target_h) // 2

    base = Image.fromarray(buf)
    overlay = Image.fromarray((img * 255).astype(np.uint8)).resize((target_w, target_h), Image.LANCZOS)
    base.paste(overlay, box=(paste_x, paste_y),
            mask=overlay if overlay.mode == "RGBA" else None)

    if debug:
        fig2, ax2 = plt.subplots(figsize=fig.get_size_inches())
        ax2.imshow(base)
        rect = patches.Rectangle((left, top), rect_w, rect_h, fill=False, edgecolor='lime', linewidth=2)
        ax2.add_patch(rect)
        ax2.set_title("Maior retângulo branco detectado")
        plt.show()

    if output_path:
        base.save(output_path)
        print(f"Figura guardada com imagem → {output_path}")
    else:
        plt.figure(figsize=fig.get_size_inches())
        plt.imshow(base)
        plt.axis("off")
        plt.tight_layout()
        plt.show()

    return True, (paste_x, paste_y, target_w, target_h)


def verify_text_overlap(fig, ax, point_margin=20):
    """
    Detects if text elements (legends, annotations, labels)
    overlap with each other or with scatter points.
    Parameters
    ----------
    fig : matplotlib.figure.Figure
    ax : matplotlib.axes.Axes
    point_margin : float
        Pixel radius around scatter points considered for collision.

    Returns
    -------
    bool
        True if NO overlaps are found, False if overlaps are detected.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    # Gather all text bounding boxes 
    text_artists = [t for t in ax.texts if t.get_visible()]
    
    legend = ax.get_legend()
    if legend is not None:
        legend_texts = legend.get_texts()
        text_artists.extend([t for t in legend_texts if t.get_visible()])
        
    text_bboxes = [t.get_window_extent(renderer=renderer) for t in text_artists]

    # Check text–text overlaps 
    for i, bbox1 in enumerate(text_bboxes):
        for j, bbox2 in enumerate(text_bboxes):
            if j <= i:
                continue
            if bbox1.overlaps(bbox2):
                print(f"Text overlap detected between '{text_artists[i].get_text()}' and '{text_artists[j].get_text()}'.")
                return False

    # Gather all scatter points 
    scatter_points = []
    for coll in ax.collections:
        if hasattr(coll, "get_offsets"):
            offsets = coll.get_offsets()
            if len(offsets) == 0:
                continue
            # Convert data coords to display (pixel) coords
            scatter_disp = ax.transData.transform(offsets)
            scatter_points.append(scatter_disp)
    if scatter_points:
        scatter_points = np.vstack(scatter_points)

    # Check text–point overlaps 
    for bbox, t in zip(text_bboxes, text_artists):
        x0, y0, x1, y1 = bbox.x0, bbox.y0, bbox.x1, bbox.y1
        if scatter_points.size > 0:
            inside_x = (scatter_points[:, 0] >= x0 - point_margin) & (scatter_points[:, 0] <= x1 + point_margin)
            inside_y = (scatter_points[:, 1] >= y0 - point_margin) & (scatter_points[:, 1] <= y1 + point_margin)
            if np.any(inside_x & inside_y):
                print(f"Text '{t.get_text()}' overlaps a scatter point.")
                return False


    return True

