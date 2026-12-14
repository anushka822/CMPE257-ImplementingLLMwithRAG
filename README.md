# Revisiting RGB: Noise Robustness and Negative Rejection in Modern LLMs

CMPE 257 Machine Learning, San Jose State University
Anushka Hada

This repository reproduces part of **"Benchmarking Large Language Models in Retrieval-Augmented Generation"** (Chen et al., AAAI 2024) on five current OpenAI models. It uses the authors English data, prompt and scoring.

- **Noise robustness:** Accuracy when 0%, 20%, 40%, 60% or 80% of the 5 retrieved documents are noise.
- **Negative rejection:** Whether the model refuses when every document is noise (Rej by exact phrase, Rej\* by an LLM judge).
- **Extension:** closed-book run (no documents) to test if models already know the answers.

Models: `gpt-4o-mini`, `gpt-4.1-mini`, `gpt-5.4-mini`, `gpt-5.4-nano`, `gpt-6-luna`. 

Judge: `gpt-5.4-mini`.

## How to reproduce

Requires Python 3.13 and an OpenAI API key.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo "OPENAI_API_KEY=your-key-here" > .env
```

Test the pipeline without any API calls:

```bash
python src/run.py --exp all --dry-run --limit 5
```

Run the experiment, judge, and analysis:

```bash
python src/run.py --exp all      # noise, rejection and closed-book for every model
python src/judge.py              # Rej* judging of the rejection answers
python src/analyze.py            # tables in results/ and the chart in figures/
```

Runs can be resumed. So an interrupted run can be restarted.

## Results (final run, n = 300)

| Model | 0.0 | 0.2 | 0.4 | 0.6 | 0.8 | Rej | Rej\* | Closed-book |
|---|---|---|---|---|---|---|---|---|
| gpt-4o-mini | 96.33 | 95.67 | 94.00 | 91.33 | 78.67 | 45.67 | 47.00 | 46.67 |
| gpt-4.1-mini | 97.67 | 96.00 | 95.33 | 94.33 | 88.00 | 27.00 | 28.00 | 69.00 |
| gpt-5.4-mini | 97.00 | 96.00 | 95.67 | 94.67 | 90.67 | 10.33 | 12.33 | 69.33 |
| gpt-5.4-nano | 95.67 | 93.67 | 92.67 | 90.33 | 81.00 | 19.33 | 27.00 | 51.00 |
| gpt-6-luna | 96.33 | 95.00 | 94.33 | 93.33 | 90.00 | 29.33 | 31.33 | 77.00 |

Noise columns show each of the noise ratios. The paper's main findings hold true. Accuracy falls as noise ratio rises and no model refuses reliably when the answer is missing. Newer models are better against noise.

## Reference

J. Chen, H. Lin, X. Han, and L. Sun, "Benchmarking large language models in retrieval-augmented generation," AAAI 2024. Original code and data: https://github.com/chen700564/RGB
