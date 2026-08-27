# app.py – Root Streamlit launcher | Harshit Gola – Data Analytics & ML Bootcamp
import streamlit as st
import sys, pathlib, subprocess, nbformat

ROOT_DIR = pathlib.Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from streamlit_bootcamp.common.header import show_header, render_chapter_image
from streamlit_bootcamp.common.utils import load_notebook, render_notebook

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Data Analytics & ML Bootcamp | Harshit Gola",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded",
)

# ── Install deps once ─────────────────────────────────────────────────────────
@st.cache_resource
def install_requirements():
    req = ROOT_DIR / "requirements.txt"
    if req.exists():
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(req)],
            check=False, capture_output=True,
        )
install_requirements()

# ── Header banner ─────────────────────────────────────────────────────────────
show_header()

# ── Discover chapters ─────────────────────────────────────────────────────────
chapter_folders = sorted([
    p for p in ROOT_DIR.iterdir()
    if p.is_dir() and p.name[:2].isdigit() and not p.name.startswith("_")
])

# ── Chapter metadata: friendly titles & what you'll learn ────────────────────
CHAPTER_META = {
    "01": {
        "emoji": "🐍",
        "subtitle": "Python Foundations",
        "desc": "Variables, data types, loops, functions, and Python's core building blocks."
    },
    "02": {
        "emoji": "🔢",
        "subtitle": "Numerical Computing with NumPy",
        "desc": "Arrays, broadcasting, vectorised math — the engine behind every ML model."
    },
    "03": {
        "emoji": "🗂️",
        "subtitle": "Data Wrangling with Pandas",
        "desc": "DataFrames, filtering, merging, and cleaning real-world messy data."
    },
    "04": {
        "emoji": "🧪",
        "subtitle": "Pandas Practice Labs",
        "desc": "Hands-on exercises: SF salaries, e-commerce purchases, and more."
    },
    "05": {
        "emoji": "📈",
        "subtitle": "Charting Insights with Matplotlib",
        "desc": "Line plots, bar charts, histograms — tell stories with your data."
    },
    "06": {
        "emoji": "🎨",
        "subtitle": "Statistical Visuals with Seaborn",
        "desc": "Beautiful statistical graphics: heatmaps, violin plots, pairplots."
    },
    "07": {
        "emoji": "⚡",
        "subtitle": "Quick Plots with Pandas",
        "desc": "Built-in Pandas visualisation for rapid exploratory data analysis."
    },
    "08": {
        "emoji": "🖥️",
        "subtitle": "Interactive Dashboards with Plotly",
        "desc": "Zoomable, hoverable, shareable interactive charts with Plotly & Cufflinks."
    },
    "09": {
        "emoji": "🌍",
        "subtitle": "Geospatial Data Visualization",
        "desc": "Choropleth maps, geographic heatmaps, and location-based analytics."
    },
    "10": {
        "emoji": "📁",
        "subtitle": "Real-World Data Projects",
        "desc": "Capstone EDA: 911 calls dataset and financial stock data analysis."
    },
    "11": {
        "emoji": "📏",
        "subtitle": "Predictive Modeling — Linear Regression",
        "desc": "Fit, evaluate, and interpret regression models on real datasets."
    },
    "13": {
        "emoji": "🔵",
        "subtitle": "Classification — Logistic Regression",
        "desc": "Binary classification, confusion matrices, ROC curves, precision-recall."
    },
    "14": {
        "emoji": "👥",
        "subtitle": "KNN — Intuition and Practice",
        "desc": "Distance-based classification, the elbow method, and feature scaling."
    },
    "15": {
        "emoji": "🌲",
        "subtitle": "Tree-Based Learning Methods",
        "desc": "Decision Trees, Random Forests, feature importance, and ensemble power."
    },
    "16": {
        "emoji": "🎯",
        "subtitle": "Margin Classifiers — SVM",
        "desc": "Hyperplanes, kernel trick, soft margins for classification & regression."
    },
    "17": {
        "emoji": "🔵",
        "subtitle": "Unsupervised Clustering — K-Means",
        "desc": "Find hidden groups in data without labels. Elbow method + practical projects."
    },
    "18": {
        "emoji": "📉",
        "subtitle": "Dimensionality Reduction — PCA",
        "desc": "Reduce high-dimensional data while preserving variance. Visualise clusters."
    },
    "19": {
        "emoji": "⭐",
        "subtitle": "Building Recommendation Engines",
        "desc": "Collaborative and content-based filtering — build a movie recommender."
    },
    "20": {
        "emoji": "💬",
        "subtitle": "Text Analytics and NLP",
        "desc": "Tokenisation, TF-IDF, sentiment analysis, spam classifier from scratch."
    },
    "21": {
        "emoji": "⚡",
        "subtitle": "Scalable Data with PySpark",
        "desc": "Distributed computing basics: RDDs, transformations, and Spark ML."
    },
    "22": {
        "emoji": "🧠",
        "subtitle": "Neural Networks and Deep Learning",
        "desc": "TensorFlow basics, MNIST digits, Estimator API, and your first deep model."
    },
    "23": {
        "emoji": "🔬",
        "subtitle": "Scientific Computing with SciPy",
        "desc": "Signal processing, optimisation, statistics, and numerical integration."
    },
}

# ── Sidebar: chapter navigator ────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        "<h2 style='color:#7eb3ff;margin-bottom:4px;'>📚 Chapters</h2>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='font-size:0.82rem;color:#8a9cc5;margin-bottom:12px;'>"
        "Select a chapter to begin</p>",
        unsafe_allow_html=True,
    )

    chapter_names = [p.name for p in chapter_folders]
    selected_name = st.radio(
        "chapters",
        chapter_names,
        label_visibility="collapsed",
        format_func=lambda n: f"{CHAPTER_META.get(n[:2], {}).get('emoji', '📘')}  {n.replace('-', ' ')}",
    )
    st.markdown("---")

    # Mini terminal
    st.markdown("<p style='font-size:0.85rem;font-weight:600;'>💻 Mini Terminal</p>", unsafe_allow_html=True)
    terminal_input = st.text_input("Command:", key="terminal_input", label_visibility="collapsed",
                                   placeholder="e.g. pip install seaborn")
    if st.button("▶ Run", use_container_width=True):
        if terminal_input:
            with st.status(f"Running: `{terminal_input}`", expanded=True) as status:
                res = subprocess.run(terminal_input, shell=True, capture_output=True, text=True)
                if res.stdout:
                    st.code(res.stdout[:2000])
                if res.stderr:
                    st.error(res.stderr[:800])
                status.update(label="Done ✅", state="complete")

# ── Main area ─────────────────────────────────────────────────────────────────
if selected_name:
    module_path = ROOT_DIR / selected_name
    chapter_num = selected_name[:2]
    meta = CHAPTER_META.get(chapter_num, {})

    # Chapter hero card
    col_img, col_info = st.columns([3, 2])

    with col_img:
        render_chapter_image(module_path)   # ← shows chapter_image.png base64-encoded

    with col_info:
        st.markdown(
            f"<h2 style='color:#4B6CB7;margin-top:0;'>{meta.get('emoji','📘')} "
            f"{meta.get('subtitle', selected_name.replace('-',' '))}</h2>",
            unsafe_allow_html=True,
        )
        if meta.get("desc"):
            st.markdown(
                f"<p style='font-size:1.05rem;color:#444;line-height:1.6;'>{meta['desc']}</p>",
                unsafe_allow_html=True,
            )

        # Chapter utilities
        st.markdown("---")
        st.markdown("**📁 Upload data files**")
        uploaded_files = st.file_uploader(
            "Upload Data/Assets", accept_multiple_files=True,
            label_visibility="collapsed",
        )
        if uploaded_files:
            for uf in uploaded_files:
                (module_path / uf.name).write_bytes(uf.getbuffer())
            st.success(f"✅ Uploaded {len(uploaded_files)} file(s) to `{selected_name}`")

        st.markdown("**📓 Create new notebook**")
        new_nb_name = st.text_input("Notebook name", key="new_nb_name",
                                    placeholder="e.g. My-Practice-Notebook")
        if st.button("➕ Create Notebook", use_container_width=True):
            if new_nb_name:
                nb = nbformat.v4.new_notebook()
                nb.cells.append(nbformat.v4.new_markdown_cell(
                    f"# {new_nb_name}\n\n**Author: Harshit Gola**  \n"
                    f"*{meta.get('subtitle', 'Data Analytics & ML Series')}*"
                ))
                nb.cells.append(nbformat.v4.new_code_cell(""))
                (module_path / f"{new_nb_name}.ipynb").write_text(
                    nbformat.writes(nb), encoding="utf-8"
                )
                st.success(f"Created `{new_nb_name}.ipynb`!")
                st.rerun()

    st.markdown("---")

    # Notebook picker
    notebooks = sorted([f.name for f in module_path.glob("*.ipynb")])
    if not notebooks:
        st.info("ℹ️ No notebooks in this chapter yet. Create one above!")
    else:
        # Tab-style labels: lesson vs exercise vs solution
        def nb_label(n):
            nl = n.lower()
            if "solution" in nl:
                return f"✅ {n}"
            if "exercise" in nl or "project" in nl:
                return f"🧪 {n}"
            return f"📖 {n}"

        selected_nb = st.selectbox(
            "📒 Choose a notebook:",
            notebooks,
            format_func=nb_label,
        )
        if selected_nb:
            st.markdown(
                f"<p style='font-size:0.88rem;color:#888;'>Viewing: "
                f"<code>{selected_name}/{selected_nb}</code></p>",
                unsafe_allow_html=True,
            )
            nb_node = load_notebook(str(module_path / selected_nb))
            if nb_node:
                with st.spinner("Loading notebook…"):
                    render_notebook(nb_node, str(module_path / selected_nb))

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;font-size:0.82rem;color:#999;'>"
    "© Harshit Gola · Data Analytics &amp; ML Bootcamp · "
    "<a href='https://www.linkedin.com/in/harshitgola/' target='_blank'>LinkedIn</a></p>",
    unsafe_allow_html=True,
)
