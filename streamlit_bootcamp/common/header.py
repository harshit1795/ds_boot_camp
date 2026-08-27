"""header.py – Branded header for Harshit Gola's Data Analytics & ML Bootcamp."""
import streamlit as st
import pathlib, base64

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def _img_b64(path: pathlib.Path):
    if path.exists():
        ext = path.suffix.lstrip(".").lower()
        mime = "image/png" if ext == "png" else f"image/{ext}"
        b64 = base64.b64encode(path.read_bytes()).decode()
        return f"data:{mime};base64,{b64}"
    return None


def show_header():
    """Render a clean branded top banner."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }

    .hg-banner {
        background: linear-gradient(135deg, #1a1f3c 0%, #2d3a8c 60%, #4B6CB7 100%);
        border-radius: 14px;
        padding: 28px 36px;
        display: flex;
        align-items: center;
        gap: 28px;
        margin-bottom: 18px;
        box-shadow: 0 4px 24px rgba(75,108,183,0.18);
    }
    .hg-banner-text h1 {
        margin: 0 0 4px 0;
        font-size: 2rem;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: -0.5px;
    }
    .hg-banner-text p { margin: 0; font-size: 0.97rem; color: #b8c8f0; }
    .hg-banner-text a { color: #7eb3ff; text-decoration: none; }
    .hg-banner-text a:hover { text-decoration: underline; }

    .hg-badge {
        background: rgba(255,255,255,0.10);
        border: 1px solid rgba(255,255,255,0.18);
        border-radius: 20px;
        padding: 3px 12px;
        font-size: 0.82rem;
        color: #d0e4ff;
        display: inline-block;
        margin-top: 8px;
        margin-right: 6px;
    }

    section[data-testid="stSidebar"] { background: #0f1630 !important; }
    section[data-testid="stSidebar"] * { color: #c9d8f5 !important; }
    section[data-testid="stSidebar"] .stRadio label { font-size: 0.9rem !important; }

    .chapter-img-card {
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0,0,0,0.18);
        margin-bottom: 18px;
    }
    .chapter-img-card img { width: 100%; display: block; }

    hr { border-color: rgba(75,108,183,0.15) !important; }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="hg-banner">
      <div class="hg-banner-text">
        <h1>📊 Data Analytics &amp; ML Bootcamp</h1>
        <p>
          By <strong>Harshit Gola</strong> &nbsp;·&nbsp;
          <a href="https://www.linkedin.com/in/harshitgola/" target="_blank">LinkedIn</a> &nbsp;·&nbsp;
          <a href="https://www.harshitgola.com/" target="_blank">Website</a>
        </p>
        <span class="hg-badge">🐍 Python</span>
        <span class="hg-badge">📊 Data Analysis</span>
        <span class="hg-badge">🤖 Machine Learning</span>
        <span class="hg-badge">🎬 YouTube Series</span>
      </div>
    </div>
    """, unsafe_allow_html=True)


def render_chapter_image(chapter_folder: pathlib.Path):
    """Show the chapter illustration image if it exists (base64 encoded for reliability)."""
    for fname in ["chapter_image.png", "chapter_image.jpg"]:
        img_path = chapter_folder / fname
        if img_path.exists():
            b64 = _img_b64(img_path)
            if b64:
                st.markdown(
                    f'<div class="chapter-img-card">'
                    f'<img src="{b64}" alt="Chapter Illustration" /></div>',
                    unsafe_allow_html=True,
                )
            return


# Legacy alias
def render_header():
    show_header()
