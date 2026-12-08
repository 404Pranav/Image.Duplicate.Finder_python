
from pathlib import Path
import shutil


def move_duplicates_to_review(duplicate_groups):
    """
    Move extra exact duplicate images into a separate
    review folder. Keep the first image in each group.
    """

    moved_files = []

    for group in duplicate_groups:

        # Keep the first image
        # Move only the remaining duplicates
        for image in group["images"][1:]:

            source = Path(image["path"])

            if not source.exists():
                continue

            # Create review folder outside scanned folder
            review_folder = (
                source.parent.parent
                / f"{source.parent.name}_duplicate_review"
            )

            review_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            destination = review_folder / source.name

            # Prevent overwriting existing files
            counter = 1

            while destination.exists():

                destination = review_folder / (
                    f"{source.stem}_{counter}{source.suffix}"
                )

                counter += 1

            # Move file safely
            shutil.move(str(source), str(destination))

            moved_files.append({
                "original": str(source),
                "new_location": str(destination)
            })

    return moved_files
