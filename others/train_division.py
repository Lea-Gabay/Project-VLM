import os
import json
import random
import shutil
import argparse


def split_dataset(
    image_folder,
    json_path,
    output_folder,
    train_size=None,
    test_size=None,
    val_size=None,
    ratios=None,
    seed=42
):
    random.seed(seed)

    # Load metadata
    with open(json_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    # Keep only images that exist in metadata
    all_images = [
        img for img in os.listdir(image_folder)
        if img in metadata
    ]

    if not all_images:
        raise ValueError("No matching images found between folder and JSON.")

    random.shuffle(all_images)

    total_images = len(all_images)


    if ratios:
        if len(ratios) != 3:
            raise ValueError("Ratios must be 3 values: train test val")

        train_size = int(total_images * ratios[0])
        test_size = int(total_images * ratios[1])
        val_size = total_images - train_size - test_size

    else:
        if None in (train_size, test_size, val_size):
            raise ValueError("Provide either sizes OR ratios.")

        total_needed = train_size + test_size + val_size
        if total_images < total_needed:
            raise ValueError(
                f"Not enough images. Found {total_images}, need {total_needed}."
            )

    train_imgs = all_images[:train_size]
    test_imgs = all_images[train_size:train_size + test_size]
    val_imgs = all_images[train_size + test_size:
                          train_size + test_size + val_size]


    def save_subset(subset_name, img_list):
        subset_dir = os.path.join(output_folder, subset_name, "images")
        os.makedirs(subset_dir, exist_ok=True)

        subset_metadata = {img: metadata[img] for img in img_list}

        for img in img_list:
            src = os.path.join(image_folder, img)
            dst = os.path.join(subset_dir, img)
            shutil.copy2(src, dst)

        with open(
            os.path.join(output_folder, subset_name, "metadata.json"),
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(subset_metadata, f, indent=4, ensure_ascii=False)

    os.makedirs(output_folder, exist_ok=True)

    save_subset("train", train_imgs)
    save_subset("test", test_imgs)
    save_subset("validation", val_imgs)

    print("Dataset split complete!")
    print(f"Train: {len(train_imgs)}")
    print(f"Test: {len(test_imgs)}")
    print(f"Validation: {len(val_imgs)}")
    print(f"Saved to: {os.path.abspath(output_folder)}")




def main():
    parser = argparse.ArgumentParser(
        description="Split dataset into train/test/validation subsets."
    )

    parser.add_argument("--images", required=True,
                        help="Path to image folder")

    parser.add_argument("--json", required=True,
                        help="Path to metadata JSON")

    parser.add_argument("--output", required=True,
                        help="Output folder")

    parser.add_argument("--train", type=int,
                        help="Train size (absolute number)")

    parser.add_argument("--test", type=int,
                        help="Test size (absolute number)")

    parser.add_argument("--val", type=int,
                        help="Validation size (absolute number)")

    parser.add_argument("--ratios", nargs=3, type=float,
                        help="Train/Test/Val ratios (e.g. 0.7 0.15 0.15)")

    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed for reproducibility")

    args = parser.parse_args()

    split_dataset(
        image_folder=args.images,
        json_path=args.json,
        output_folder=args.output,
        train_size=args.train,
        test_size=args.test,
        val_size=args.val,
        ratios=args.ratios,
        seed=args.seed
    )


if __name__ == "__main__":
    main()

