import streamlit as st
import pathlib

def render_header():
    logo_path = pathlib.Path(__file__).parent.parent / "assets" / "SOT Logo.png"
    col1, col2 = st.columns([1, 3])
    with col1:
        if logo_path.exists():
            st.image(str(logo_path), width=200)
    with col2:
        st.title("Source of Truth Bootcamp")
        st.markdown(
            "Created by [Harshit Gola](https://www.harshitgola.com) for the "
            "['Source of truth' newsletter](https://www.linkedin.com/newsletters/source-of-truth-sot-7437687249598763008/)."
        )
        st.markdown("---")

def render_sidebar(current_module: str, modules: list[str]):
    st.sidebar.title("Modules")
    for mod in modules:
        if mod == current_module:
            st.sidebar.markdown(f"* **{mod}**")
        else:
            st.sidebar.markdown(f"* {mod}")
    st.sidebar.markdown("---")
    st.sidebar.info("Navigate using the links above.")

def show_header():
    """Compatibility wrapper for existing imports."""
    render_header()
