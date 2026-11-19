# Explores the contents of the en.json dataset.
# Finds the amount of negative and positive documents available.
# Through this exploration it was found that the dataset contained 300 total questions.
# The answers bank for each question contains varied spellings. Ex, "art" and "Art" are both correct responses.
# The analysis shows that not every document contains the same amount of positive documents, with some being less than 5 total.
# Many answers are nested which refer to AND or OR statements when running the query.
 
import json

# Stores en.json data in records
records = []

# Opens and reads in en.json line by line
with open("dataset/en.json", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            records.append(json.loads(line))

# Dataset Analysis 
print("\n --------------------------------- en.json ---------------------------------")

print("Number of questions:", len(records))
print("Keys:", records[0].keys())

print("\n --------------------------------- Query ---------------------------------")
print(json.dumps(records[0], indent=2, ensure_ascii=False)[:100])
r = records[0]
print()
print("Query:", r["query"])
print("Answer:", r["answer"])
print("\n --------------------------------- Documents With/Without Answers ---------------------------------")
print("# positive:", len(r["positive"]), "| # negative:", len(r["negative"]))
print()
print("First positive doc:", r["positive"][0][:100])
print("First negative doc:", r["negative"][0][:100])

# Counts the numnber of 
pos_counts = [len(r["positive"]) for r in records]
neg_counts = [len(r["negative"]) for r in records]
print("positive: min", min(pos_counts), "max", max(pos_counts))
print("negative: min", min(neg_counts), "max", max(neg_counts))
print("\n --------------------------------- Queries With Not Enough Positive Documents---------------------------------")
print("questions with fewer than 5 positives:", sum(c < 5 for c in pos_counts))

print("\n --------------------------------- Structure of Answers---------------------------------")
nested = sum(any(isinstance(a, list) for a in r["answer"]) for r in records)
print("answers with nested lists:", nested, "of", len(records))
print()