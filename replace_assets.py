import os
import glob
import json

def update_notebooks():
    ipynb_files = glob.glob('**/*.ipynb', recursive=True)
    
    # Filter out virtual envs or system folders if any
    ipynb_files = [f for f in ipynb_files if '.git' not in f and 'venv' not in f and '.gemini' not in f]
    
    count = 0
    for file in ipynb_files:
        try:
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Simple string replacements
            if 'Pierian_Data_Logo.png' in content or 'pieriandata.com' in content:
                # Replace the logo image name
                content = content.replace('Pierian_Data_Logo.png', 'sot_logo.png')
                
                # Replace the link
                content = content.replace('http://www.pieriandata.com', 'https://www.linkedin.com/newsletters/source-of-truth-7437687249598763008/')
                
                with open(file, 'w', encoding='utf-8') as f:
                    f.write(content)
                count += 1
                
        except Exception as e:
            print(f"Could not process {file}: {e}")
            
    print(f"Total notebooks updated: {count}")

if __name__ == "__main__":
    print("Starting asset replacement...")
    update_notebooks()
    print("Done.")
