
from pathlib import Path
from PIL import Image

folder = Path(__file__).resolve().parent / "test_images"

# Find an existing image
image_files = [
    file for file in folder.iterdir()
    if file.suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]
    and file.name != "phash_test_variant.jpg"
]

if not image_files:
    print("No images found in test_images folder.")

else:
    source = image_files[0]

    # Open original image
    with Image.open(source) as img:
        img = img.convert("RGB")

        # Resize to 80% of original dimensions
        new_width = int(img.width * 0.8)
        new_height = int(img.height * 0.8)

        modified = img.resize(
            (new_width, new_height),
            Image.Resampling.LANCZOS
        )

        # Save as a compressed JPEG
        output = folder / "phash_test_variant.jpg"
        modified.save(output, quality=70)

    print("Original image:", source.name)
    print("Modified image:", output.name)
    print("Test image created successfully!")
