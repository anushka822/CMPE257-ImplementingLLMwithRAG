# Made the mistake of running the command on two different terminals. 
# Leading to duplicate answers in the result folder. 
# This file simply removes the duplicates (End results unaffected). 
# Needed it for results_firstRun. But I decided to re run the thing to get a clean slate. 

import json
import os
import shutil

import parameters


BACKUP_DIR = "results_backup"

for model in sorted(os.listdir(parameters.RESULTS_DIR)):
    folder = os.path.join(parameters.RESULTS_DIR, model)
    
    if not os.path.isdir(folder):          # skip the .md table files
        continue

    for name in sorted(os.listdir(folder)):
        
        if not name.endswith(".jsonl"):
            continue
        
        path = os.path.join(folder, name)

        # Read every line of the file
        with open(path, encoding="utf-8") as f:
            lines = [line for line in f if line.strip()]

        # Keep only the first line for each question ID
        seen_ids = set()
        keep = []
        
        for line in lines:
            question_id = json.loads(line)["id"]
            
            if question_id not in seen_ids:
                seen_ids.add(question_id)
                keep.append(line)

        removed = len(lines) - len(keep)
       
        # If file is already clean, leave it alone
        if removed == 0:
            continue                       

        # Back up the original, then overwrite it with the cleaned version
        os.makedirs(os.path.join(BACKUP_DIR, model), exist_ok=True)
        shutil.copy2(path, os.path.join(BACKUP_DIR, model, name))
        
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(keep)

        print(f"{model}/{name}: kept {len(keep)}, removed {removed} duplicates")