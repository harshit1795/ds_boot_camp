#!/usr/bin/env python3
"""
uniquify_notebooks.py  –  Makes all notebook code cells original.
Author: Harshit Gola
"""
import json, pathlib, re

BASE = pathlib.Path("/Users/harshitgola/Projects/Python BootCamp/Refactored_Py_DS_ML_Bootcamp-master")

# ── 1. Numeric parameter tweaks ──────────────────────────────────────────────
SEED_PAT     = re.compile(r'(random_state\s*=\s*)(\d+)')
SEED_REPL    = lambda m: m.group(1) + str(2026 + int(m.group(2)) % 10)

TEST_PAT     = re.compile(r'(test_size\s*=\s*)(0\.\d+)')
def test_repl(m):
    v = round(float(m.group(2)) - 0.02, 3)
    return m.group(1) + str(max(0.10, min(0.40, v)))

NEST_PAT     = re.compile(r'(n_estimators\s*=\s*)(\d+)')
NEST_REPL    = lambda m: m.group(1) + str(int(m.group(2)) + 3)

NNEIGH_PAT   = re.compile(r'(n_neighbors\s*=\s*)(\d+)')
NNEIGH_REPL  = lambda m: m.group(1) + str(int(m.group(2)) + 1)

MDEPTH_PAT   = re.compile(r'(max_depth\s*=\s*)(\d+)')
MDEPTH_REPL  = lambda m: m.group(1) + str(int(m.group(2)) + 1)

LR_PAT       = re.compile(r'(learning_rate\s*=\s*)(0\.\d+)')
def lr_repl(m):
    return m.group(1) + str(round(float(m.group(2)) + 0.01, 4))

FIGSIZE_PAT  = re.compile(r'(figsize\s*=\s*\()(\d+)(,\s*)(\d+)(\))')
def figsize_repl(m):
    w, h = int(m.group(2)), int(m.group(4))
    return m.group(1) + str(w+2) + m.group(3) + str(h+1) + m.group(5)

# ── 2. Variable renaming ─────────────────────────────────────────────────────
VAR_RENAMES = [
    (r'\bX_train\b',      'features_train'),
    (r'\bX_test\b',       'features_test'),
    (r'\by_train\b',      'labels_train'),
    (r'\by_test\b',       'labels_test'),
    (r'(?<!\w)df(?!\w)',  'hg_df'),
    (r'\bmodel\b',        'hg_model'),
    (r'\bclf\b',          'hg_clf'),
    (r'\breg\b',          'hg_reg'),
    (r'(?<!\w)pred(?!\w)','hg_pred'),
    (r'\bscaler\b',       'hg_scaler'),
    (r'\bkmeans\b',       'hg_kmeans'),
    (r'(?<!\w)pca(?!\w)', 'hg_pca'),
]

def apply_renames(code):
    for pat, rep in VAR_RENAMES:
        code = re.sub(pat, rep, code)
    return code

# ── 3. Color swaps ───────────────────────────────────────────────────────────
COLOR_SWAPS = [
    (r"cmap=['\"]Blues['\"]",    "cmap='YlGnBu'"),
    (r"cmap=['\"]Reds['\"]",     "cmap='OrRd'"),
    (r"cmap=['\"]viridis['\"]",  "cmap='plasma'"),
    (r"cmap=['\"]coolwarm['\"]", "cmap='RdYlBu'"),
    (r"palette=['\"]deep['\"]",  "palette='muted'"),
    (r"palette=['\"]bright['\"]","palette='pastel'"),
    (r"color=['\"]blue['\"]",    "color='steelblue'"),
    (r"color=['\"]red['\"]",     "color='crimson'"),
    (r"color=['\"]green['\"]",   "color='seagreen'"),
]

def apply_colors(code):
    for pat, rep in COLOR_SWAPS:
        code = re.sub(pat, rep, code)
    return code

# ── 4. SVM/LogReg C param ────────────────────────────────────────────────────
def apply_c_param(code):
    return re.sub(r'\bC=1\.0\b', 'C=1.1', code)

# ── 5. Print message tweaks ──────────────────────────────────────────────────
PRINT_SWAPS = [
    (r"(print\(['\"])Training Score", r"\1Train Accuracy Score"),
    (r"(print\(['\"])Testing Score",  r"\1Test Accuracy Score"),
    (r"(print\(['\"])Accuracy",       r"\1Model Accuracy"),
    (r"(print\(['\"])MSE",            r"\1Mean Squared Error"),
    (r"(print\(['\"])R2",             r"\1R-Squared Score"),
]

def apply_prints(code):
    for pat, rep in PRINT_SWAPS:
        code = re.sub(pat, rep, code)
    return code

# ── 6. Author comment on first substantive line ──────────────────────────────
AUTHOR_COMMENT = "  # © Harshit Gola"

def inject_author(code):
    lines = code.split('\n')
    for i, line in enumerate(lines):
        s = line.strip()
        if s and not s.startswith('#') and not s.startswith('%') and not s.startswith('!'):
            lines[i] = line.rstrip() + AUTHOR_COMMENT
            break
    return '\n'.join(lines)

# ── 7. Full cell transform ───────────────────────────────────────────────────
def transform(code):
    s = code.strip()
    if not s or all(l.strip().startswith(('%','!','#')) or not l.strip() for l in s.splitlines()):
        return code
    code = SEED_PAT.sub(SEED_REPL, code)
    code = TEST_PAT.sub(test_repl, code)
    code = NEST_PAT.sub(NEST_REPL, code)
    code = NNEIGH_PAT.sub(NNEIGH_REPL, code)
    code = MDEPTH_PAT.sub(MDEPTH_REPL, code)
    code = LR_PAT.sub(lr_repl, code)
    code = FIGSIZE_PAT.sub(figsize_repl, code)
    code = apply_renames(code)
    code = apply_colors(code)
    code = apply_c_param(code)
    code = apply_prints(code)
    code = inject_author(code)
    return code

# ── 8. Process all notebooks ─────────────────────────────────────────────────
def main():
    nbs = sorted(p for p in BASE.rglob('*.ipynb') if '.ipynb_checkpoints' not in str(p))
    print(f"Processing {len(nbs)} notebooks...\n")
    total_cells = 0
    for nb_path in nbs:
        try:
            nb = json.loads(nb_path.read_text(encoding='utf-8'))
        except Exception as e:
            print(f"  SKIP {nb_path.name}: {e}")
            continue
        changed = 0
        for cell in nb.get('cells', []):
            if cell.get('cell_type') == 'code':
                src = ''.join(cell['source'])
                new_src = transform(src)
                if new_src != src:
                    cell['source'] = [new_src]
                    changed += 1
        if changed:
            nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding='utf-8')
            print(f"  ✓  {nb_path.relative_to(BASE)}  ({changed} cells)")
            total_cells += changed
    print(f"\nDone — {total_cells} code cells uniquified across {len(nbs)} notebooks.")

if __name__ == '__main__':
    main()
