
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


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PixelGuard | Duplicate Image Finder",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_FOLDER = str(BASE_DIR / "test_images")


# ==========================================
# FUTURISTIC UI DESIGN
# ==========================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background: linear-gradient(135deg, #080d1b 0%, #101a30 55%, #0b1222 100%);
    color: #f4f7ff;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

/* Text visibility */
h1, h2, h3, h4, p, label, span {
    color: #f4f7ff;
}

h1 {
    font-size: 2.7rem !important;
    font-weight: 800 !important;
}

h2 {
    font-weight: 750 !important;
}

h3 {
    font-weight: 700 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0b1428;
    border-right: 1px solid #233754;
}

[data-testid="stSidebar"] h2 {
    color: #42d9ff;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #172640, #101b31);
    border: 1px solid #29466c;
    padding: 22px 20px;
    border-radius: 16px;
    box-shadow: 0 5px 20px rgba(0, 0, 0, 0.25);
}

[data-testid="stMetricLabel"] {
    color: #a9bdd9 !important;
    font-size: 0.9rem !important;
}

[data-testid="stMetricValue"] {
    color: #42d9ff !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #087cf0, #04c9df);
    color: white !important;
    border: none;
    border-radius: 10px;
    padding: 0.65rem 1.2rem;
    font-weight: 700;
    transition: 0.25s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: linear-gradient(90deg, #04c9df, #087cf0);
    box-shadow: 0 0 18px rgba(4, 201, 223, 0.35);
    transform: translateY(-2px);
}

/* Input fields */
.stTextInput input {
    background: #14223a !important;
    color: white !important;
    border: 1px solid #355477 !important;
    border-radius: 9px !important;
}

.stSlider {
    color: #42d9ff;
}

/* Sections */
.section-card {
    background: linear-gradient(145deg, #14223a, #101a2e);
    border: 1px solid #29466c;
    border-radius: 16px;
    padding: 20px 24px;
    margin: 12px 0 22px 0;
}

.hero {
    background: linear-gradient(110deg, #122c50, #123d62, #10233e);
    border: 1px solid #28618a;
    border-radius: 20px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero-label {
    color: #43dcff;
    font-size: 0.85rem;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-description {
    color: #d4e4f8;
    font-size: 1.05rem;
}

.small-label {
    color: #8fa9c9;
    font-size: 0.85rem;
}

/* Image styling */
[data-testid="stImage"] img {
    border-radius: 12px;
    border: 1px solid #355477;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
    border-bottom: 1px solid #29466c;
}

.stTabs [data-baseweb="tab"] {
    color: #b8cbe5;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: #42d9ff !important;
}

/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid #29466c;
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #29466c;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <div class="hero-label">INTELLIGENT IMAGE MANAGEMENT SYSTEM</div>
    <h1>🔷 PixelGuard</h1>
    <div class="hero-description">
        Smart Duplicate Image Finder
        <br>
        Detect duplicate images, identify visual similarities,
        and recover storage space safely.
    </div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("## 🔷 PixelGuard")
    st.caption("IMAGE ANALYSIS CONTROL PANEL")

    st.divider()

    st.markdown("### 📂 Scan Configuration")

    folder_path = st.text_input(
        "Image folder path",
        value=DEFAULT_FOLDER,
        help="Enter the full path of the folder containing images."
    )

    st.markdown("### 🎯 Similarity Settings")

    threshold = st.slider(
        "Similarity threshold",
        min_value=0,
        max_value=20,
        value=5,
        help="A lower threshold is stricter."
    )

    st.caption(
        "Lower value = stricter similarity matching."
    )

    st.divider()

    scan_clicked = st.button(
        "🔍  START IMAGE SCAN",
        type="primary",
        use_container_width=True
    )

    st.divider()

    st.markdown("### ⚙️ System Information")
    st.caption("Detection: SHA-256 + pHash")
    st.caption("Processing: Local Python")
    st.caption("Cleanup: Safe review folder")


# ==========================================
# SESSION STATE
# ==========================================

if "scan_results" not in st.session_state:
    st.session_state.scan_results = None

if "cleanup_message" not in st.session_state:
    st.session_state.cleanup_message = None


# ==========================================
# SCAN FUNCTION
# ==========================================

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


# ==========================================
# SCAN EXECUTION
# ==========================================

if scan_clicked:

    try:
        with st.spinner("Analyzing images and detecting duplicates..."):

            st.session_state.scan_results = perform_scan(
                folder_path,
                threshold
            )

            st.session_state.cleanup_message = None

        st.success("Scan completed successfully!")

    except Exception as error:
        st.error(f"Scanning failed: {error}")


# ==========================================
# DASHBOARD RESULTS
# ==========================================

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

    # ======================================
    # OVERVIEW
    # ======================================

    st.markdown("## 📊 Analysis Overview")
    st.caption("A summary of your latest image scan.")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "TOTAL IMAGES",
        len(images),
        help="Total images detected in the selected folder."
    )

    col2.metric(
        "EXACT DUPLICATES",
        len(exact_duplicates)
    )

    col3.metric(
        "SIMILAR PAIRS",
        len(similar_images)
    )

    col4.metric(
        "SPACE RECOVERABLE",
        f"{recoverable_size_mb:.2f} MB"
    )

    st.markdown(
        f'<div class="section-card">'
        f'<span class="small-label">TOTAL STORAGE ANALYZED</span>'
        f'<h2 style="color:#42d9ff;">{total_size_mb:.2f} MB</h2>'
        f'</div>',
        unsafe_allow_html=True
    )

    if st.session_state.cleanup_message:
        st.success(st.session_state.cleanup_message)

    # ======================================
    # TABS
    # ======================================

    tab1, tab2, tab3, tab4 = st.tabs([
        "📁 Exact Duplicates",
        "🔎 Similar Images",
        "📊 Scan Report",
        "🧹 Safe Cleanup"
    ])

    # ======================================
    # TAB 1: EXACT DUPLICATES
    # ======================================

    with tab1:

        st.markdown("## 📁 Exact Duplicate Images")

        st.caption(
            "Images with identical file content detected using SHA-256."
        )

        if exact_duplicates:

            for index, group in enumerate(
                exact_duplicates,
                start=1
            ):

                with st.container(border=True):

                    st.markdown(f"### Duplicate Group {index}")

                    st.caption(
                        f"{len(group['images'])} identical image copies found."
                    )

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

            st.success("No exact duplicate images found!")

    # ======================================
    # TAB 2: SIMILAR IMAGES
    # ======================================

    with tab2:

        st.markdown("## 🔎 Visually Similar Images")

        st.caption(
            "Images that look similar but may have different file contents."
        )

        if similar_images:

            for index, pair in enumerate(
                similar_images,
                start=1
            ):

                with st.container(border=True):

                    st.markdown(f"### Similarity Match {index}")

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

                    st.markdown(
                        f"**Similarity Score:** "
                        f"<span style='color:#42d9ff;font-size:22px;'>"
                        f"{pair['similarity']}%</span>",
                        unsafe_allow_html=True
                    )

                    st.write(
                        f"**Hamming Distance:** {pair['distance']}"
                    )

        else:

            st.success("No visually similar images found!")

    # ======================================
    # TAB 3: CSV REPORT
    # ======================================

    with tab3:

        st.markdown("## 📊 Scan Report")

        report_rows = []

        for index, group in enumerate(
            exact_duplicates,
            start=1
        ):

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

        for index, pair in enumerate(
            similar_images,
            start=1
        ):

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
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                label="⬇️ DOWNLOAD CSV REPORT",
                data=csv_data,
                file_name="duplicate_image_report.csv",
                mime="text/csv"
            )

        else:

            st.info(
                "No duplicate or similar images found to include in the report."
            )

    # ======================================
    # TAB 4: SAFE CLEANUP
    # ======================================

    with tab4:

        st.markdown("## 🧹 Safe Duplicate Cleanup")

        st.markdown(
            """
            <div class="section-card">
                <h3 style="color:#42d9ff;">Protect your original images</h3>
                <p>
                    Extra exact duplicate files will be moved into a separate
                    review folder. Your original retained copy is preserved,
                    and files are not permanently deleted.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if exact_duplicates:

            st.warning(
                f"{len(duplicate_files)} extra duplicate file(s) "
                f"can be moved to the review folder."
            )

            confirm = st.checkbox(
                "I understand and want to move the duplicate copies."
            )

            if st.button(
                "🧹 MOVE DUPLICATES TO REVIEW FOLDER",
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

                    st.session_state.scan_results = perform_scan(
                        folder_path,
                        threshold
                    )

                    st.rerun()

                except Exception as error:

                    st.error(f"Cleanup failed: {error}")

        else:

            st.success("No exact duplicate files available for cleanup.")

else:

    st.markdown("""
    <div class="section-card">
        <h2 style="color:#42d9ff;">Welcome to PixelGuard</h2>
        <p style="font-size:17px;">
            Your intelligent image analysis dashboard is ready.
        </p>
        <p>
            1. Select your image folder from the sidebar.
            <br>
            2. Adjust the similarity threshold.
            <br>
            3. Click START IMAGE SCAN to analyze your images.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info("Waiting for your first image scan...")
