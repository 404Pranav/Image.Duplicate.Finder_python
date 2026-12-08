import pandas as pd
import streamlit as st
from pathlib import Path
from PIL import Image

from src.detector import (
    scan_folder,
    find_exact_duplicates,
    find_similar_images
)

from src.cleanup import move_duplicates_to_review


# ---------------------------------
# PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Smart Duplicate Image Finder",
    page_icon="🖼️",
    layout="wide"
)

st.title("🖼️ Smart Duplicate Image Finder")

st.write(
    "Find exact duplicates, visually similar images "
    "and manage duplicate files safely."
)


# ---------------------------------
# INPUTS
# ---------------------------------

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_FOLDER = str(BASE_DIR / "test_images")

folder_path = st.text_input(
    "Enter image folder path",
    value=DEFAULT_FOLDER
)

threshold = st.slider(
    "Similarity threshold",
    min_value=0,
    max_value=20,
    value=5
)


# ---------------------------------
# SESSION STATE
# ---------------------------------

if "scan_results" not in st.session_state:
    st.session_state.scan_results = None

if "cleanup_message" not in st.session_state:
    st.session_state.cleanup_message = None


# ---------------------------------
# SCAN FUNCTION
# ---------------------------------

def perform_scan(folder, similarity_threshold):

    images = scan_folder(folder)

    exact_duplicates = find_exact_duplicates(images)

    similar_images = find_similar_images(
        images,
        threshold=similarity_threshold
    )

    return {
        "images": images,
        "exact_duplicates": exact_duplicates,
        "similar_images": similar_images
    }


# ---------------------------------
# SCAN BUTTON
# ---------------------------------

if st.button("🔍 Scan Images", type="primary"):

    try:
        with st.spinner("Scanning images..."):

            st.session_state.scan_results = perform_scan(
                folder_path,
                threshold
            )

            st.session_state.cleanup_message = None

        st.success("Image scanning completed!")

    except Exception as error:
        st.error(f"Scanning failed: {error}")


# ---------------------------------
# DISPLAY RESULTS
# ---------------------------------

results = st.session_state.scan_results

if results is not None:

    images = results["images"]
    exact_duplicates = results["exact_duplicates"]
    similar_images = results["similar_images"]

    # Storage calculations
    total_size = sum(
        Path(image["path"]).stat().st_size
        for image in images
    )

    duplicate_files = [
        image
        for group in exact_duplicates
        for image in group["images"][1:]
    ]

    recoverable_size = sum(
        Path(image["path"]).stat().st_size
        for image in duplicate_files
    )

    total_size_mb = total_size / (1024 * 1024)
    recoverable_size_mb = recoverable_size / (1024 * 1024)

    # Dashboard statistics
    st.divider()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Images", len(images))

    col2.metric(
        "Exact Duplicate Groups",
        len(exact_duplicates)
    )

    col3.metric(
        "Similar Image Pairs",
        len(similar_images)
    )

    col4.metric(
        "Potential Storage Savings",
        f"{recoverable_size_mb:.2f} MB"
    )

    st.caption(
        f"Total image storage: {total_size_mb:.2f} MB"
    )

    # Cleanup feedback
    if st.session_state.cleanup_message:
        st.success(st.session_state.cleanup_message)

    st.divider()

    # ---------------------------------
    # EXACT DUPLICATES
    # ---------------------------------

    st.header("📁 Exact Duplicate Images")

    if exact_duplicates:

        for index, group in enumerate(
            exact_duplicates,
            start=1
        ):

            st.subheader(f"Duplicate Group {index}")

            columns = st.columns(
                min(len(group["images"]), 3)
            )

            for i, image in enumerate(group["images"]):

                with columns[i % len(columns)]:

                    try:
                        with Image.open(image["path"]) as img:
                            st.image(
                                img.copy(),
                                caption=image["name"],
                                width="stretch"
                            )

                    except Exception as error:
                        st.warning(str(error))

    else:
        st.info("No exact duplicate images found.")

    st.divider()

    # ---------------------------------
    # VISUALLY SIMILAR IMAGES
    # ---------------------------------

    st.header("🔎 Visually Similar Images")

    if similar_images:

        for index, pair in enumerate(
            similar_images,
            start=1
        ):

            st.subheader(f"Similar Pair {index}")

            col1, col2 = st.columns(2)

            with col1:
                with Image.open(pair["image1_path"]) as img:
                    st.image(
                        img.copy(),
                        caption=pair["image1"],
                        width="stretch"
                    )

            with col2:
                with Image.open(pair["image2_path"]) as img:
                    st.image(
                        img.copy(),
                        caption=pair["image2"],
                        width="stretch"
                    )

            st.write(
                f"Similarity: {pair['similarity']}%"
            )

            st.write(
                f"Hamming Distance: {pair['distance']}"
            )

            st.divider()

    else:
        st.info("No visually similar images found.")

    # ---------------------------------
    # SAFE CLEANUP
    # ---------------------------------

    
    # ---------------------------------
    # EXPORT SCAN REPORT
    # ---------------------------------

    st.divider()

    st.header("📊 Download Scan Report")

    report_rows = []

    # Add exact duplicate information
    for index, group in enumerate(exact_duplicates, start=1):

        keeper = group["images"][0]

        for duplicate in group["images"][1:]:

            report_rows.append({
                "Detection Type": "Exact Duplicate",
                "Group": index,
                "Image 1": keeper["name"],
                "Image 2": duplicate["name"],
                "Similarity": "100%",
                "Hamming Distance": 0,
                "Image 1 Path": keeper["path"],
                "Image 2 Path": duplicate["path"],
                "Duplicate Size (MB)": round(
                    Path(duplicate["path"]).stat().st_size
                    / (1024 * 1024), 3
                )
            })


    # Add visually similar image information
    for index, pair in enumerate(similar_images, start=1):

        report_rows.append({
            "Detection Type": "Visually Similar",
            "Group": index,
            "Image 1": pair["image1"],
            "Image 2": pair["image2"],
            "Similarity": f"{pair['similarity']}%",
            "Hamming Distance": pair["distance"],
            "Image 1 Path": pair["image1_path"],
            "Image 2 Path": pair["image2_path"],
            "Duplicate Size (MB)": ""
        })


    if report_rows:

        report_df = pd.DataFrame(report_rows)

        csv_data = report_df.to_csv(
            index=False
        ).encode("utf-8")

        st.dataframe(
            report_df,
            use_container_width=True
        )

        st.download_button(
            label="⬇️ Download CSV Report",
            data=csv_data,
            file_name="duplicate_image_report.csv",
            mime="text/csv"
        )

    else:

        st.info("No duplicate or similar images found to include in the report.")
    

    st.header("🧹 Safe Duplicate Cleanup")

    if exact_duplicates:

        st.warning(
            "This action moves extra exact duplicate files "
            "into a separate review folder. "
            "It does not permanently delete them."
        )

        confirm = st.checkbox(
            "I understand and want to move the duplicate copies."
        )

        if st.button(
            "Move Duplicate Copies to Review Folder",
            disabled=not confirm,
            type="primary"
        ):

            try:

                moved_files = move_duplicates_to_review(
                    exact_duplicates
                )

                st.session_state.cleanup_message = (
                    f"Successfully moved {len(moved_files)} "
                    "duplicate file(s) to the review folder."
                )

                # Scan again to refresh the results
                st.session_state.scan_results = perform_scan(
                    folder_path,
                    threshold
                )

                st.rerun()

            except Exception as error:
                st.error(f"Cleanup failed: {error}")

    else:
        st.info("There are no exact duplicates to move.")

else:

    st.info(
        "Enter your image folder path and click Scan Images."
    )
