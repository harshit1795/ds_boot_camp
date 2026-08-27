import pandas as pd
import glob
import os
import random

def randomize_datasets():
    csv_files = glob.glob('**/*.csv', recursive=True)
    
    # Filter out files that might belong to virtual envs or system folders if any
    csv_files = [f for f in csv_files if '.git' not in f and 'venv' not in f and '.gemini' not in f]
    
    count = 0
    for file in csv_files:
        try:
            # Read the CSV
            df = pd.read_csv(file)
            
            # If the dataframe is not empty and has rows
            if not df.empty and len(df) > 1:
                # Shuffle the rows
                df = df.sample(frac=1, random_state=random.randint(1, 10000)).reset_index(drop=True)
                
                # Save back to CSV
                df.to_csv(file, index=False)
                print(f"Randomized (shuffled): {file}")
                count += 1
        except Exception as e:
            print(f"Could not process {file}: {e}")
            
    print(f"Total datasets randomized: {count}")

if __name__ == "__main__":
    print("Starting dataset randomization...")
    randomize_datasets()
    print("Done.")
