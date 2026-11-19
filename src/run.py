# Runs the experiments

# Usage
# python src/run.py --exp noise         # noise robustness: noise 0.0, 0.2, 0.4, 0.6, 0.8
# python src/run.py --exp rejection     # negative rejection: noise 1.0 (all documents are noise)
# python src/run.py --exp closed_book   # extension: no documents at all
# python src/run.py --exp all           # all three
# 
# --limit 5      only the first 5 questions
# --dry-run      fake model, no API calls, no cost (tests the pipeline)

# Each run writes one line per question to the results folder

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
import parameters
from data import build_docs, load_questions
from llm import FakeModel, OpenAIChat
from metrics import is_correct, is_rejection, label_response
from prompts import build_messages, load_prompt

# Results stored under proper name
def results_path(model, name):
    folder = os.path.join(parameters.RESULTS_DIR, model)
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, f"{name}.jsonl")


def already_done(path):
    # No file yet so nothing is done. 
    if not os.path.exists(path):
        return set()
    
    with open(path, encoding="utf-8") as f:
        # Collects the ID of every question answered. So if I need to rerun, my progress is saved. 
        return {json.loads(line)["id"] for line in f if line.strip()}

# Runs one experiment setting across all questions.
def run_one_setting(llm, model, questions, prompt, noise_rate, name, passage_num):
    path = results_path(model, name)
    # ID already done
    done = already_done(path)
    todo = [q for q in questions if q["id"] not in done]
    
    print(f"[{model}] {name}: {len(done)} already done, {len(todo)} to run")
    
    # All done
    if not todo:
        return
    
    # Function for just one question. 
    def answer(q):
        
        if passage_num == 0:
            docs, n_good, n_bad = [], 0, 0
        else:
            # Build docs is where it choose the neg/pos documents for each noise ratio. 
            docs, n_good, n_bad = build_docs(q, noise_rate, parameters.SEED, passage_num)
        
        messages = build_messages(prompt, docs, q["query"])
        
        try:
            prediction = llm.ask(messages)
        
        except Exception as e:  
            print("  error on question", q['id'], ":", e)  # a re-run retries the missing ones
            return None
        # scores the responses to be 0,1,-1
        labels = label_response(prediction, q["answer"])
        
        return {
            "id": q["id"], "query": q["query"], "answer": q["answer"],
            "noise_rate": noise_rate, "n_good": n_good, "n_bad": n_bad,
            "docs": docs, "prediction": prediction, "labels": labels,
            "correct": is_correct(labels), "rejected": is_rejection(labels),
        }

    finished = 0
    
    # Allows multiple side by side calls to make the experiment faster
    with open(path, "a", encoding="utf-8") as f, ThreadPoolExecutor(parameters.MAX_WORKERS) as pool:
        
        for row in pool.map(answer, todo):
            
            if row is not None:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                
                # saved immediately, so a crash loses nothing
                f.flush()  
            finished += 1
            
            # Progresses every 25 question. Prints the progress report. 
            if finished % 25 == 0 or finished == len(todo):
                print(f"  {finished}/{len(todo)}")


def main():
    # Decides which experiment to run
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp", required=True, choices=["noise", "rejection", "closed_book", "all"])
    parser.add_argument("--limit", type=int, help="only the first N questions")
    parser.add_argument("--dry-run", action="store_true", help="fake model, no API calls")
    args = parser.parse_args()
    
    
    # Gets questions from en.json
    questions = load_questions(parameters.DATA_PATH)
    
    if args.limit:
        # Only keeps the first N
        questions = questions[:args.limit]
        
    # Gets the prompt in the config folder
    prompt = load_prompt(parameters.PROMPT_PATH)
    print("Loads", len(questions), "questions")

    experiments = ["noise", "rejection", "closed_book"] if args.exp == "all" else [args.exp]
    models = ["dry-run"] if args.dry_run else parameters.MODELS

    for model in models:
        # Use fakemodel or OpenAIChat model
        if args.dry_run:
            llm = FakeModel()
        else: 
            llm = OpenAIChat(model, parameters.TEMPERATURE, parameters.TOP_P)
        
        
        for exp in experiments:
            # Different choices of experiments. 
            if exp == "noise":
                for noise_rate in parameters.NOISE_RATES:
                    run_one_setting(llm, model, questions, prompt, noise_rate, f"noise_{noise_rate}", parameters.PASSAGE_NUM)
            
            elif exp == "rejection":
                run_one_setting(llm, model, questions, prompt, parameters.REJECTION_NOISE_RATE,
                                "rejection", parameters.PASSAGE_NUM)
            
            elif exp == "closed_book":
                run_one_setting(llm, model, questions, prompt, 0.0, "closed_book", passage_num=0)
        
        if not llm.sampling_supported:
            print("NOTE for report:", model, "ran with its default temperature/top_p, not 0.2/1.")


if __name__ == "__main__":
    main()
