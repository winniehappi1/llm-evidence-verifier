# LLM Evidence Verifier

A Natural Language Processing project (Factuality and Verification track) that tests whether checking an LLM's claims against Wikipedia improves its answers.

**Main finding:** In this small test, verification did not improve results. Coverage fell by one fact after an excerpt about a city's former role was treated as contradicting a correct answer.

## Results

The main evaluation used 12 questions about national capitals and seats of government. Coverage is the number of correctly answered requested facts out of 22 scorable facts. One ambiguous fact about Germany was excluded from both conditions.

| Condition | Correct requested facts | Coverage |
|---|---|---|
| Original answers | 21/22 | 95.5% |
| After verification | 20/22 | 90.9% |

A separate cost rerun averaged 5.08 additional Groq calls per answer (60 verification calls and 1 revision call across 12 questions).

### Examples

- **Bolivia (pilot):** The revision removed an incorrect detail about the judiciary and kept both requested facts.
- **Burundi:** An excerpt described Bujumbura's former role. The verifier treated it as a contradiction and removed Gitega, the correct political capital.
- **Micronesia:** The verifier checked the claim naming Palikir, but a separate error about its municipality remained.

## How It Works

1. Generate an answer with `openai/gpt-oss-20b` through Groq.
2. Select one claim per answer and write a search query in the cases CSV (done manually in this evaluation).
3. Retrieve up to five English Wikipedia search excerpts and label each `supported`, `contradicted` or `insufficient_evidence`.
4. Revise the answer using the first excerpt labeled `contradicted`. Otherwise, keep the original.
5. Score both answers against reference facts and record the extra model calls.

## Setup

Run from the project root on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install groq python-dotenv
```

Create a `.env` file beside the Python scripts, and keep it listed in `.gitignore`:

```
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

## Run the Evaluation

To generate a fresh baseline (skip this if you already have `results/evaluation_baseline.json`):

```bash
python generate_baseline.py --evaluation
```

Then run retrieval, verification and revision, using a new output filename each time:

```bash
python run_evaluation.py \
  --baseline results/evaluation_baseline.json \
  --cases data/evaluation_cases.csv \
  --output results/evaluation_rerun.jsonl
```

Each record includes the original answer, revised answer, status and any evidence that triggered a revision. Live Wikipedia results can change between runs.

## Demo

The static demo replays saved examples and needs no API key:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory demo
```

Then open http://localhost:8000.

## Limitations

- One model, a small set of geography questions and one manually selected claim per answer.
- Coverage measures requested facts only, so other factual errors may not be counted.
- Short excerpts can lack context, and one false contradiction can cause a harmful edit.

## About Me

I'm **Winnie Happi**, a data professional with an MS in Data Science from UT Austin. I'm interested in making AI systems more reliable. Connect with me on LinkedIn.

<a href="https://www.linkedin.com/in/winnie-happi-799b96352/"><img src="https://img.icons8.com/color/48/000000/linkedin.png" alt="LinkedIn" width="30"></a>
