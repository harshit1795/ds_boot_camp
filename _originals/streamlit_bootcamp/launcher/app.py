# launcher/app.py – Streamlit launcher for all notebook apps
import streamlit as st
import sys
import pathlib
import glob
import os

# Add project root to sys.path so 'streamlit_bootcamp' is importable
project_root = str(pathlib.Path(__file__).resolve().parents[2])
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from streamlit_bootcamp.common.header import show_header
from streamlit_bootcamp.common.utils import load_notebook, render_notebook

# Define the base directory for notebooks/apps
BASE_DIR = pathlib.Path(__file__).resolve().parents[2]

@st.cache_resource
def install_requirements():
    req_path = BASE_DIR / "requirements.txt"
    if req_path.exists():
        print(f"Installing dependencies from {req_path}...")
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req_path)], check=False)
        print("Dependencies installed/checked successfully.")

install_requirements()

st.set_page_config(page_title="Python Bootcamp", layout="wide", page_icon="🐍")

# Inject Custom CSS to increase font sizes
st.markdown("""
    <style>
    html, body, [class*="css"] {
        font-size: 18px !important;
    }
    .stMarkdown p, .stText {
        font-size: 1.15rem !important;
        line-height: 1.6 !important;
    }
    h1 { font-size: 2.8rem !important; }
    h2 { font-size: 2.2rem !important; }
    h3 { font-size: 1.8rem !important; }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    </style>
""", unsafe_allow_html=True)

show_header()

st.markdown("<h1 style='text-align: center; color: #4B6CB7;'>🐍 Python Bootcamp Explorer</h1>", unsafe_allow_html=True)
st.markdown("---")

# Collect available app modules (folders) that start with digits
app_folders = sorted([p.name for p in BASE_DIR.iterdir() if p.is_dir() and p.name[:2].isdigit()])

st.sidebar.title("📚 Modules")
selected_module = st.sidebar.radio("Select a module", app_folders)

if selected_module:
    module_path = BASE_DIR / selected_module
    st.subheader(f"Module: {selected_module}")
    
    # Find all notebooks in this module
    notebooks = sorted([f.name for f in module_path.glob("*.ipynb")])
    
    # UI: Sidebar Utilities for the selected module
    st.sidebar.markdown("---")
    st.sidebar.subheader(f"🛠️ Module Utilities")
    st.sidebar.caption(f"Active in: {selected_module}")
    
    # Upload files to this module
    uploaded_files = st.sidebar.file_uploader("Upload Data/Assets to Module", accept_multiple_files=True)
    if uploaded_files:
        for uploaded_file in uploaded_files:
            file_path = module_path / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
        st.sidebar.success(f"Uploaded {len(uploaded_files)} file(s)!")
        
    # Create new notebook
    new_nb_name = st.sidebar.text_input("New Notebook Name (no .ipynb)", key="new_nb_name")
    if st.sidebar.button("Create Notebook", use_container_width=True):
        if new_nb_name:
            import nbformat
            nb = nbformat.v4.new_notebook()
            nb.cells.append(nbformat.v4.new_code_cell(""))
            new_nb_path = module_path / f"{new_nb_name}.ipynb"
            with open(new_nb_path, "w", encoding="utf-8") as f:
                nbformat.write(nb, f)
            st.sidebar.success(f"Created {new_nb_name}.ipynb!")
            st.rerun()

    # Re-fetch notebooks in case one was just created
    notebooks = sorted([f.name for f in module_path.glob("*.ipynb")])
    
    if not notebooks:
        st.info("No notebooks found in this module.")
    else:
        selected_nb = st.selectbox("Select a Notebook to view:", notebooks)
        if selected_nb:
            nb_path = module_path / selected_nb
            nb_node = load_notebook(str(nb_path))
            if nb_node:
                with st.spinner("Rendering Notebook..."):
                    render_notebook(nb_node, str(nb_path))

st.sidebar.markdown("---")
st.sidebar.subheader("💻 Mini Terminal")
st.sidebar.caption("Run backend commands (e.g., pip install tensorflow)")
terminal_input = st.sidebar.text_input("Command:", key="terminal_input", label_visibility="collapsed")
if st.sidebar.button("Run Command", use_container_width=True):
    if terminal_input:
        import subprocess
        with st.sidebar.status(f"Running: {terminal_input}", expanded=True) as status:
            res = subprocess.run(terminal_input, shell=True, capture_output=True, text=True)
            if res.stdout:
                st.sidebar.code(res.stdout)
            if res.stderr:
                st.sidebar.error(res.stderr)
            status.update(label="Finished execution", state="complete")
