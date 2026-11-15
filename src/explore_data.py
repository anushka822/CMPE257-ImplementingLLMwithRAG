import json

records = []
with open("data/en.json", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            records.append(json.loads(line))

print("Number of questions:", len(records))
print("Keys:", records[0].keys())
print(json.dumps(records[0], indent=2, ensure_ascii=False)[:50])
r = records[0]
print("Query:", r["query"])
print("Answer:", r["answer"])
print("# positive:", len(r["positive"]), "| # negative:", len(r["negative"]))
print("First positive doc:", r["positive"][0][:50])
print("First negative doc:", r["negative"][0][:50])


pos_counts = [len(r["positive"]) for r in records]
neg_counts = [len(r["negative"]) for r in records]
print("positive: min", min(pos_counts), "max", max(pos_counts))
print("negative: min", min(neg_counts), "max", max(neg_counts))
print("questions with fewer than 5 positives:", sum(c < 5 for c in pos_counts))

nested = sum(any(isinstance(a, list) for a in r["answer"]) for r in records)
print("answers with nested lists:", nested, "of", len(records))