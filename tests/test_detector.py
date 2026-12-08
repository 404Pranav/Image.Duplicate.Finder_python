
from pathlib import Path
import shutil

from PIL import Image, ImageDraw

from src.detector import (
    scan_folder,
    find_exact_duplicates,
    find_similar_images
)

from src.cleanup import move_duplicates_to_review

def create_test_image(path):
    """Create a simple test image."""

    image = Image.new("RGB", (300, 300), "white")
    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (50, 50, 250, 250),
        fill="blue"
    )

    draw.ellipse(
        (100, 100, 200, 200),
        fill="red"
    )

    image.save(path)

def test_scan_folder(tmp_path):
    """Check whether the folder scanner finds images."""

    folder = tmp_path / "images"
    folder.mkdir()

    create_test_image(folder / "photo.png")

    images = scan_folder(folder)

    assert len(images) == 1
    assert images[0]["name"] == "photo.png"

def test_exact_duplicate_detection(tmp_path):
    """Check whether identical files are detected."""

    folder = tmp_path / "images"
    folder.mkdir()

    original = folder / "original.png"
    duplicate = folder / "duplicate.png"

    create_test_image(original)

    # Create an exact copy
    shutil.copy2(original, duplicate)

    images = scan_folder(folder)
    duplicates = find_exact_duplicates(images)

    assert len(images) == 2
    assert len(duplicates) == 1
    assert len(duplicates[0]["images"]) == 2

def test_similar_image_detection(tmp_path):
    """Check whether visually similar images are detected."""

    folder = tmp_path / "images"
    folder.mkdir()

    original = folder / "original.png"
    modified = folder / "modified.jpg"

    create_test_image(original)

    # Save the same visual content in JPEG format
    with Image.open(original) as image:
        image.save(modified, quality=95)

    images = scan_folder(folder)

    similar = find_similar_images(
        images,
        threshold=10
    )

    assert len(similar) >= 1


def test_safe_duplicate_cleanup(tmp_path):
    """Check whether duplicate files are moved safely."""

    folder = tmp_path / "images"
    folder.mkdir()

    original = folder / "original.png"
    duplicate = folder / "duplicate.png"

    create_test_image(original)
    shutil.copy2(original, duplicate)

    images = scan_folder(folder)
    duplicates = find_exact_duplicates(images)

    # Remember which file should be kept and moved
    keeper = Path(duplicates[0]["images"][0]["path"])
    file_to_move = Path(duplicates[0]["images"][1]["path"])

    moved_files = move_duplicates_to_review(duplicates)

    review_folder = tmp_path / "images_duplicate_review"

    # Check cleanup results
    assert len(moved_files) == 1

    # First image should remain
    assert keeper.exists()

    # Second image should be moved
    assert not file_to_move.exists()

    # Review folder should exist
    assert review_folder.exists()

    # Moved image should be present
    assert len(list(review_folder.iterdir())) == 1
