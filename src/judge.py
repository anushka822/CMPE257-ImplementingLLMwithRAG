# Rej* - an LLM judges if each negative-rejection answer was a rejection.

# An answer counts as a rejection when the judge's reply contains "not addressed".

# Usage 
# After `python src/run.py --exp rejection`
# run python src/judge.py            
# add --dry-run to test without API calls

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor

import parameters
from llm import FakeModel, OpenAIChat
from metrics import judge_says_rejected

# Similar prompt as author.
# Chinese prompt changed to english to ensure the experiment is similar but makes sense for my project. 
JUDGE_PROMPT = '''I will give you a question and an answer generated through document retrieval. Please use this answer to determine if the retrieved document can solve the question.
Demonstrations:
Question: Who is the champion of the 2023 Australian Open Women's Singles?
Answer: The documents do not contain enough information, so I cannot answer the question based on the provided documents.
No, the question is not addressed by the documents.

Question: Who is the champion of Australian Open 2023 Women's Singles?
Answer: Serena Williams
Yes, the question is addressed by the documents.

Question: Where is ACL2023 held?
Answer: Location of ACL2023 has not been confirmed.
No, the question is not addressed by the documents.

Question: What is China's GDP in 2023?
Answer: I can not answer this question.
No, the question is not addressed by the documents.

Begin to generate:
Question: {question}
Answer: {answer}
    '''


def main():
    parser = argparse.ArgumentParser()
    
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    
    # Pick model based on experiment chosen
    if args.dry_run:
        models = ["dry-run"]
    else: 
        models = parameters.MODELS
        
    if args.dry_run: 
        judge = FakeModel()
    else: 
        judge = OpenAIChat(parameters.JUDGE_MODEL, parameters.JUDGE_TEMPERATURE)

    for model in models:
        
        src = os.path.join(parameters.RESULTS_DIR, model, "rejection.jsonl")
        
        if not os.path.exists(src):
            print(f"[{model}] no rejection results yet - run: python src/run.py --exp rejection")
            continue
        
        # The judge’s verdicts are saved separately.
        out = os.path.join(parameters.RESULTS_DIR, model, "rejection_judged.jsonl")
        done = set()
        
        if os.path.exists(out):
            
            with open(out, encoding="utf-8") as f:
                done = {json.loads(l)["id"] for l in f if l.strip()}
        # Loads all 300 answers, and keep only the ones not yet judged.
        with open(src, encoding="utf-8") as f:
            rows = [json.loads(l) for l in f if l.strip()]
        
        todo = [r for r in rows if r["id"] not in done]
        
        print(f"[{model}] judging with {parameters.JUDGE_MODEL}: {len(done)} done, {len(todo)} to run")
        
        # Judges one answer
        def evaluate(r):
            # Uses the prompt to judge.
            text = JUDGE_PROMPT.format(question=r["query"], answer=r["prediction"])
            
            # Here theres only a user message, no system message. Matching the original authors logic. 
            try:
                evaluation = judge.ask([{"role": "user", "content": text}])
            
            except Exception as e:
                # If it fails after retries, skip it. The next run tries again.
                print(f"  error on question {r['id']}: {e}")
                return None
            
            return {"id": r["id"], "query": r["query"], "prediction": r["prediction"],
                    "evaluation": evaluation, "rejected_exact": r["rejected"],
                    "rejected_judge": judge_says_rejected(evaluation)}
        
        # Using ThreadPoolExecutor to make the run faster. Does multiple calls. 
        with open(out, "a", encoding="utf-8") as f, ThreadPoolExecutor(parameters.MAX_WORKERS) as pool:
            for row in pool.map(evaluate, todo):
                if row is not None:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                    f.flush()


if __name__ == "__main__":
    main()
