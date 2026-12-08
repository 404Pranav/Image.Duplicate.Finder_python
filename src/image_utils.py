
import hashlib
from pathlib import Path
from PIL import Image

# Supported image formats
SUPPORTED_FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tiff"}


def is_image(file_path):
    """
    Check whether the given file is a supported image.
    """
    path = Path(file_path)
    return path.suffix.lower() in SUPPORTED_FORMATS


def get_file_hash(file_path):
    """
    Generate SHA-256 hash of a file.
    Exact duplicate files will have the same hash.
    """
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def get_image_info(file_path):
    """
    Get basic information about an image.
    """
    try:
        with Image.open(file_path) as img:
            width, height = img.size
            image_format = img.format

        return {
            "path": str(file_path),
            "name": Path(file_path).name,
            "width": width,
            "height": height,
            "format": image_format,
            "size": Path(file_path).stat().st_size
        }

    except Exception as error:
        print(f"Could not read {file_path}: {error}")
        return None
    
#This file will handle basic image operations, such as:
#- Checking whether a file is an image.
#- Reading an image.
#- Calculating its file size.
#- Generating a unique hash for exact duplicate detection.