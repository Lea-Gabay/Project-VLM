import os
import json
import random
import shutil


def split_dataset(image_folder, json_path, output_folder,
                  train_size=1400, test_size=210, val_size=210,
                  seed=42):  # <- seed opcional
    # Set seed for reproducibility
    random.seed(seed)

    # Load metadata
    with open(json_path, 'r', encoding='utf-8') as f:
        metadata = json.load(f)

    # Get all image filenames that exist in the folder
    all_images = [img for img in os.listdir(image_folder)
                  if img in metadata]

    # Shuffle for randomness (now deterministic)
    random.shuffle(all_images)

    total_needed = train_size + test_size + val_size
    if len(all_images) < total_needed:
        raise ValueError(
            f"Not enough images. Found {len(all_images)}, need {total_needed}."
        )

    # Split
    train_imgs = all_images[:train_size]
    test_imgs = all_images[train_size:train_size + test_size]
    val_imgs = all_images[train_size + test_size:
                          train_size + test_size + val_size]

    # Helper to save subset
    def save_subset(subset_name, img_list):
        subset_dir = os.path.join(output_folder, subset_name, "images")
        os.makedirs(subset_dir, exist_ok=True)
        subset_metadata = {img: metadata[img] for img in img_list}

        # Copy images
        for img in img_list:
            src = os.path.join(image_folder, img)
            dst = os.path.join(subset_dir, img)
            shutil.copy2(src, dst)

        # Save JSON
        with open(os.path.join(output_folder, subset_name, "metadata.json"), "w", encoding="utf-8") as f:
            json.dump(subset_metadata, f, indent=4, ensure_ascii=False)

    # Save each subset
    save_subset("train", train_imgs)
    save_subset("test", test_imgs)
    save_subset("validation", val_imgs)

    print("Dataset split complete!")
    print(f"Train: {len(train_imgs)}, Test: {len(test_imgs)}, Validation: {len(val_imgs)}")


img_folder = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/synthetic_figures_simple_w_range_resize"
json_path = "C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/synthetic_figures_simple_w_range_resize/all_points.json"
out_folder = 'C:/Users/Admin/OneDrive - Universidade de Lisboa/Tese/dataset2.0/train/synthetic_figures_simple_w_range_resize'

split_dataset(img_folder, json_path, out_folder)
