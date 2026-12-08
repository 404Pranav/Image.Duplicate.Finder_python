
# Smart Duplicate Image Finder

A Python-based image management application that identifies
exact duplicate and visually similar images using image hashing.

## Features

- Exact duplicate detection using SHA-256.
- Visual similarity detection using Perceptual Hashing (pHash).
- Hamming distance-based image comparison.
- Interactive Streamlit dashboard.
- Image storage analysis.
- Safe duplicate cleanup using a review folder.
- CSV report generation.
- Automated testing using pytest.

## Technologies Used

- Python
- Streamlit
- OpenCV
- Pillow
- ImageHash
- NumPy
- Pandas
- Pytest
- Git and GitHub

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd python-project
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Application

```bash
python -m streamlit run app.py
```

## Run Tests

```bash
python -m pytest -v
```

## How It Works

1. Scan a selected image folder.
2. Calculate SHA-256 hashes to identify exact duplicates.
3. Calculate perceptual hashes to identify visually similar images.
4. Compare perceptual hashes using Hamming distance.
5. Display results and storage statistics.
6. Export a CSV report.
7. Move extra exact duplicates into a separate review folder.

## Safety

The application does not permanently delete duplicate images.
Extra exact duplicates are moved into a separate review folder.

## Project Status

Core functionality implemented and automated tests passing.

## Author

Pranav Sarwade
