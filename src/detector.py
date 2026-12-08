
import imagehash
from PIL import Image
from pathlib import Path
from collections import defaultdict

from src.image_utils import is_image, get_file_hash


def scan_folder(folder_path):
    """
    Scan a folder and collect information about all supported images.
    """

    folder = Path(folder_path)

    if not folder.exists() or not folder.is_dir():
        raise ValueError("Please provide a valid folder path.")

    images = []

    for file_path in folder.rglob("*"):

        if file_path.is_file() and is_image(file_path):

            try:
                image_data = {
                    "path": str(file_path),
                    "name": file_path.name,
                    "hash": get_file_hash(file_path)
                }

                images.append(image_data)

            except (OSError, PermissionError) as error:
                print(f"Skipping {file_path}: {error}")

    return images


def find_exact_duplicates(images):
    """
    Group images having the same SHA-256 hash.
    """

    hash_groups = defaultdict(list)

    for image in images:
        hash_groups[image["hash"]].append(image)

    duplicates = []

    for image_hash, group in hash_groups.items():

        if len(group) > 1:
            duplicates.append({
                "hash": image_hash,
                "images": group
            })

    return duplicates


def find_similar_images(images, threshold=5):
    """
    Find visually similar images using perceptual hashing.
    A smaller Hamming distance means greater similarity.
    """

    image_hashes = []

    # Generate perceptual hashes
    for image in images:
        try:
            with Image.open(image["path"]) as img:
                perceptual_hash = imagehash.phash(img.convert("RGB"))

            image_hashes.append({
                "path": image["path"],
                "name": image["name"],
                "phash": perceptual_hash,
                "sha256": image["hash"]
            })

        except Exception as error:
            print(f"Could not process {image['name']}: {error}")

    similar_pairs = []

    # Compare every image with every other image
    for i in range(len(image_hashes)):
        for j in range(i + 1, len(image_hashes)):

            first = image_hashes[i]
            second = image_hashes[j]

            # Skip exact duplicates already detected by SHA-256
            if first["sha256"] == second["sha256"]:
                continue

            # Calculate Hamming distance
            distance = first["phash"] - second["phash"]

            if distance <= threshold:

                similarity = (1 - distance / 64) * 100

                similar_pairs.append({
                    "image1": first["name"],
                    "image2": second["name"],
                    "image1_path": first["path"],
                    "image2_path": second["path"],
                    "distance": distance,
                    "similarity": round(similarity, 2)
                })

    return similar_pairs

