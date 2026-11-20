# Turns results into tables and a figure for the report.
# Writes to the result folder the following:
# noise_robustness.md         accuracy per noise ratio, mine vs. the authors
# negative_rejection.md       Rej and Rej*, mine vs. the authors (Table 3)
# label_accurate_subset.md    Accuracy only on questions whose 5 docs really match the noise label
# error_breakdown.md          correct / wrong answer / rejected-anyway at each noise ratio
# closed_book.md              accuracy with no documents (did the models used already know the answers?)
# failure_examples.md         samples wrong answers to check what they look like. 
# figures/noise_robustness.png

import json
import math
import os

import parameters
from paper_results import NOISE_ACCURACY, REJECTION

# Reads one result file
def load(model, name):
    path = os.path.join(parameters.RESULTS_DIR, model, f"{name}.jsonl")
    
    if not os.path.exists(path):
        # not run yet → nothing
        return None
    
    with open(path, encoding="utf-8") as f:
        # list of 300 answer dictionaries
        return [json.loads(l) for l in f if l.strip()]

# Turns the True/False into a percentage
def pct(rows, key):
    
    # No data so nothing to calculate
    if not rows:
        return None
    
    # Counts how many rows have True for this key.
    count = 0
    for r in rows:
        # True means it counts (ex: the answer was correct)
        if r[key]:          
            count += 1
    
    total = len(rows)
    
    # Percentage, rounded to 2 decimal places.
    percentage = 100 * count / total
    return round(percentage, 2)

# Builds a Markdown table. Makes it easier to see the result. Just formatting of results
def md_table(header, rows):
    fmt = lambda v: "-" if v is None else str(v)
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in rows]
    return "\n".join(lines)

# writes the table to a file and prints it
def save(name, title, table, note=""):
    # title + table + optional note
    text = f"## {title}\n\n{table}\n" + (f"\n{note}\n" if note else "")
    
    with open(os.path.join(parameters.RESULTS_DIR, f"{name}.md"), "w", encoding="utf-8") as f:
        # "w" = overwrite so its fresh each run
        f.write(text)
    
    print("\n" + text)


# Finds which models have results
def models_with_results():
    if not os.path.isdir(parameters.RESULTS_DIR):
        return []

    models = []

    # Goes through everything inside the results folders 
    for name in os.listdir(parameters.RESULTS_DIR):
        full_path = os.path.join(parameters.RESULTS_DIR, name)   

        # Keeps only folders, since each folder is one model. Skips the .md table files.
        if os.path.isdir(full_path):
            models.append(name)

    # Alphabetical order
    models.sort()
    return models

def is_label_accurate(r, noise_rate):
    # True if this questions 5 documents really have the intended number of noise ratio.
    intended_bad = math.ceil(parameters.PASSAGE_NUM * noise_rate)
    has_right_noise = r["n_bad"] == intended_bad
    has_all_docs = r["n_good"] + r["n_bad"] == parameters.PASSAGE_NUM
    return has_right_noise and has_all_docs


# Accuracy at each noise ratio, my models vs.the authors.
def accuracy_table(models):
    rates = parameters.NOISE_RATES
    header = ["Model", "n"] + [str(r) for r in rates]
    rows = []

    # One row per model of mine
    for m in models:
        n = None
        accuracies = []
        
        for noise_rate in rates:
            data = load(m, f"noise_{noise_rate}")
            
            if not data:
                accuracies.append(None)          # not run yet → "-" in the table
                continue
            
            n = len(data)
            accuracies.append(pct(data, "correct"))
        
        rows.append([f"{m} (mine)", n] + accuracies)

    # One row per model from the paper, shown underneath mine
    for paper_model, paper_accuracies in NOISE_ACCURACY.items():
        rows.append([f"{paper_model} (authors)", 300] + paper_accuracies)

    save("noise_robustness", "Noise robustness: accuracy (%) by noise ratio", md_table(header, rows))


# Accuracy on only the questions whose documents match the noise label.
def label_accurate_table(models):
    rates = parameters.NOISE_RATES
    header = ["Model"] + [str(r) for r in rates]
    rows = []

    for m in models:
        cells = []
        for noise_rate in rates:
            data = load(m, f"noise_{noise_rate}")
            if not data:
                cells.append(None)
                continue
            clean = [r for r in data if is_label_accurate(r, noise_rate)]
            cells.append(f"{pct(clean, 'correct')} (n={len(clean)})")   # accuracy + how many questions remain
        rows.append([m] + cells)

    if rows:
        save("label_accurate_subset",
             "Accuracy (%) on questions whose documents match the noise label",
             md_table(header, rows),
             "Questions with too few positive/negative documents get topped up with the other kind "
             "(authors' processdata), so their real noise level differs from the label. "
             "This table drops those questions.")


# At each noise ratio, what share of answers were correct / wrong / refused.
def error_breakdown_table(models):
    header = ["Model", "Noise", "n", "Correct", "Wrong answer", "Rejected despite answer"]
    rows = []

    for m in models:
        
        for noise_rate in parameters.NOISE_RATES:
            data = load(m, f"noise_{noise_rate}")
            
            if not data:
                continue
            
            n = len(data)
            wrong = [r for r in data if not r["correct"] and not r["rejected"]]    # answered, but wrong
            refused = [r for r in data if not r["correct"] and r["rejected"]]      # refused though the answer was there
            rows.append([m, noise_rate, n, pct(data, "correct"),
                         round(100 * len(wrong) / n, 2), round(100 * len(refused) / n, 2)])

    if rows:
        save("error_breakdown", "What happened to each question (%)", md_table(header, rows))


# Builds all three noise robustness tables.
def noise_tables(models):
    accuracy_table(models)
    label_accurate_table(models)
    error_breakdown_table(models)
    
    
def rejection_table(models):
    rows = []
    
    for m in models:
        # The 300 "all noise" answers
        data = load(m, "rejection") 
        
        if not data:
            continue
        
        # The judges verdicts
        judged = load(m, "rejection_judged")
        rows.append([f"{m} (mine)", len(data), pct(data, "rejected"),
                     pct(judged, "rejected_judge") if judged else None])
    
    for pm, (rej, rej_star) in REJECTION.items():
        rows.append([f"{pm} (authors)", 300, rej, rej_star])
    
    save("negative_rejection", "Negative rejection (%)",
         md_table(["Model", "n", "Rej (exact match)", "Rej* (LLM judge)"], rows),
         f"Rej* judge: {parameters.JUDGE_MODEL} (authors: gpt-3.5-turbo).")

# Just the closed book table, where th model was not given any answers
def closed_book_table(models):
    rows = []
    
    for m in models:
        cb, rag = load(m, "closed_book"), load(m, "noise_0.0")
        if cb:
            rows.append([m, len(cb), pct(cb, "correct"), pct(rag, "correct") if rag else None])
    
    if rows:
        save("closed_book", "Closed-book check: accuracy (%) with and without documents",
             md_table(["Model", "n", "No documents", "5 good documents (noise 0.0)"], rows),
             "RGB assumes models can't answer from memory (questions come from 2023 news). "
             "High no-document accuracy means a newer model already knows many answers.")

# Sample mistakes
def failure_examples(models, k=5):
    out = ["# Failure examples\n"]
    
    for m in models:
        
        for name, test, title in [
            ("noise_0.8", lambda r: not r["correct"] and not r["rejected"], "Wrong answer at noise 0.8"),
            ("rejection", lambda r: not r["rejected"], "Answered when it should have rejected"),]:
            
            data = load(m, name)
            
            if not data:
                continue
            
            # Tests for “is this a failure?”
            bad = [r for r in data if test(r)]
            out.append(f"\n## {m}: {title} ({len(bad)} of {len(data)})\n")
            
            for r in bad[:k]:
                
                out.append(f"- **Q:** {r['query']}\n  - **Correct answer:** {r['answer']}\n"
                           f"  - **Model:** {r['prediction'][:300]}\n")
    
    with open(os.path.join(parameters.RESULTS_DIR, "failure_examples.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(out))

# The chart
def figure(models):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    
    # Just some random colors for the figures. 
    colors = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]   # blue, orange, aqua, yellow, pink
    # a different shape for each model   
    markers = ["o", "^", "D", "v", "P"]   
    paper_color, ink, muted, grid = "#6b6a64", "#2b2b2a", "#6b6a64", "#e4e3de"
    
    rates = parameters.NOISE_RATES

    fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
    
    # the chatgpt line is just the authors results for that model. 
    ax.plot(rates, NOISE_ACCURACY["ChatGPT"], color=paper_color, lw=2, ls="--", marker="s", ms=5,
            label="ChatGPT / gpt-3.5-turbo (authors)")
    
    ax.annotate("ChatGPT (author)", (rates[-1], NOISE_ACCURACY["ChatGPT"][-1]), xytext=(8, 0),
                textcoords="offset points", va="center", fontsize=8, color=muted)
    
    # our model resuls ploted. 
    for i, m in enumerate(models[:5]):
        ys = []
        for noise_rate in rates:
            data = load(m, f"noise_{noise_rate}")
            ys.append(pct(data, "correct") if data else float("nan"))
        ax.plot(rates, ys, color=colors[i], lw=2, marker=markers[i], ms=6, label=f"{m} (mine)")

    ax.set_xticks(rates)
    ax.set_xlabel("Noise ratio (share of the 5 documents that are noise)", color=ink)
    ax.set_ylabel("Accuracy (%)", color=ink)
    ax.set_title("Noise robustness on RGB (English)", loc="left", color=ink, fontsize=12)
    ax.set_xlim(-0.05, 1.0)
    ax.grid(axis="y", color=grid, lw=0.8)
    
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    
    for s in ("left", "bottom"):
        ax.spines[s].set_color(grid)
    
    ax.tick_params(colors=muted)
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    fig.tight_layout()
    os.makedirs(parameters.FIGURES_DIR, exist_ok=True)
    path = os.path.join(parameters.FIGURES_DIR, "noise_robustness.png")
    fig.savefig(path)
    print(f"Saved {path}")


if __name__ == "__main__":
    models = models_with_results()
    
    print("Models with results:", models or "none yet")
    
    noise_tables(models)
    rejection_table(models)
    closed_book_table(models)
    failure_examples(models)
    
    if models:
        figure(models)
