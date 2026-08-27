# utils.py – helper functions for Streamlit apps
import nbformat
import pathlib
import streamlit as st
import io
import contextlib
import base64

def load_notebook(nb_path: str):
    """Load a notebook and return a nbformat.NotebookNode."""
    path = pathlib.Path(nb_path)
    if not path.is_file():
        st.error(f"Notebook not found: {nb_path}")
        return None
    with path.open("r", encoding="utf-8") as f:
        return nbformat.read(f, as_version=4)

def render_notebook(nb_node, nb_path_str):
    """Iterate over notebook cells and render them in Streamlit."""
    if nb_node is None:
        return
        
    # Maintain a persistent execution environment per notebook
    if "current_nb" not in st.session_state or st.session_state.current_nb != nb_path_str:
        st.session_state.current_nb = nb_path_str
        st.session_state.nb_env = {}
        st.session_state.cell_outputs = {}
        
    for i, cell in enumerate(nb_node.cells):
        if cell.cell_type == "markdown":
            import re
            source = cell.source
            source = re.sub(r"<a[^>]*>\s*<img[^>]*sot_logo\.png[^>]*>\s*</a>", "", source)
            source = re.sub(r"<img[^>]*sot_logo\.png[^>]*>", "", source)
            # Resolve local image references (e.g. ![alt](chapter_image.png))
            nb_dir = pathlib.Path(nb_path_str).parent
            def resolve_local_img(match):
                alt, img_path = match.group(1), match.group(2)
                if not img_path.startswith("http"):
                    full_path = nb_dir / img_path
                    if full_path.exists():
                        import base64
                        with open(full_path, "rb") as imgf:
                            b64 = base64.b64encode(imgf.read()).decode()
                        ext = full_path.suffix.lstrip(".").lower()
                        mime = "image/png" if ext == "png" else f"image/{ext}"
                        return f'<img src="data:{mime};base64,{b64}" alt="{alt}" style="max-width:100%;border-radius:8px;margin:12px 0;" />'
                return match.group(0)
            source = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", resolve_local_img, source)
            st.markdown(source, unsafe_allow_html=True)
            
        elif cell.cell_type == "code":
            with st.container():
                # Editable code block
                edited_code = st.text_area(
                    "Code", 
                    value=cell.source, 
                    height=max(100, len(cell.source.splitlines()) * 24), 
                    key=f"code_{i}",
                    label_visibility="collapsed"
                )
                
                # Removed static output rendering to require the user to explicitly click "Run Cell"
                
                # Interactive execution button
                if st.button("▶ Run Cell", key=f"run_btn_{i}"):
                    out = io.StringIO()
                    err_msg = None
                    with contextlib.redirect_stdout(out):
                        try:
                            # Execute shell commands and clean source
                            import subprocess
                            clean_source_lines = []
                            for line in edited_code.splitlines():
                                line_stripped = line.strip()
                                if line_stripped.startswith("!"):
                                    cmd = line_stripped[1:]
                                    print(f"Running shell command: {cmd}")
                                    cmd_res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
                                    if cmd_res.stdout:
                                        print(cmd_res.stdout)
                                    if cmd_res.stderr:
                                        print(cmd_res.stderr)
                                elif not line_stripped.startswith("%"):
                                    clean_source_lines.append(line)
                            clean_source = "\n".join(clean_source_lines)
                            
                            # Change directory to notebook's location so relative file paths work
                            import os
                            import ast
                            original_cwd = os.getcwd()
                            nb_dir = pathlib.Path(nb_path_str).parent
                            os.chdir(nb_dir)
                            result = None
                            try:
                                tree = ast.parse(clean_source)
                                if tree.body:
                                    last_node = tree.body[-1]
                                    if isinstance(last_node, ast.Expr):
                                        exec_tree = ast.Module(body=tree.body[:-1], type_ignores=[])
                                        exec(compile(exec_tree, filename="<ast>", mode="exec"), st.session_state.nb_env)
                                        eval_tree = ast.Expression(body=last_node.value)
                                        result = eval(compile(eval_tree, filename="<ast>", mode="eval"), st.session_state.nb_env)
                                    else:
                                        exec(clean_source, st.session_state.nb_env)
                            finally:
                                os.chdir(original_cwd)
                                
                            # Check for active matplotlib plots and save them
                            plot_image = None
                            try:
                                import matplotlib.pyplot as plt
                                if plt.get_fignums():
                                    fig = plt.gcf()
                                    img_buf = io.BytesIO()
                                    fig.savefig(img_buf, format='png', bbox_inches='tight')
                                    plot_image = img_buf.getvalue()
                                    plt.close(fig)
                            except Exception:
                                pass
                        except Exception as e:
                            err_msg = str(e)
                    
                    st.session_state.cell_outputs[i] = {
                        "stdout": out.getvalue(),
                        "result": result if ('result' in locals() and result is not None) else None,
                        "error": err_msg,
                        "plot_image": plot_image if 'plot_image' in locals() else None
                    }
                
                # Render persisted output
                if i in st.session_state.cell_outputs:
                    out_data = st.session_state.cell_outputs[i]
                    if out_data.get("error"):
                        st.error(f"❌ Error: {out_data['error']}")
                    else:
                        st.success("✅ Cell executed successfully")
                        
                    if out_data.get("stdout"):
                        st.info("Output from run:")
                        st.text(out_data["stdout"])
                    if out_data.get("result") is not None:
                        st.write(out_data["result"])
                    if out_data.get("plot_image"):
                        st.image(out_data["plot_image"])
            
            st.markdown("---")
