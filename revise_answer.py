import json
import os
from pathlib import Path
import argparse

from dotenv import load_dotenv
from groq import Groq
from verify_with_retrieval import find_contradiction

PROJECT_DIR = Path(__file__).resolve().parent
RESULTS_DIR = PROJECT_DIR / "results"


def main():
    parser = argparse.ArgumentParser(description="Revise a saved baseline answer.")
    parser.add_argument("--id", default="P04", help="Question ID, such as P04.")
    parser.add_argument("--claim", required=True, help="Claim from the original answer.")
    parser.add_argument("--query", required=True, help="Wikipedia search terms.")
    args = parser.parse_args()
    question_id = args.id.strip().upper()

    baseline_file = RESULTS_DIR / "baseline_answers.json"
    answers = json.loads(baseline_file.read_text(encoding="utf-8"))
    '''
    original = next((row for row in answers if row["id"] == "P04"), None)
    if original is None:
        raise SystemExit("P04 is missing from results/baseline_answers.json.")
    '''
    original = next((row for row in answers if row["id"] == question_id), None)
    if original is None:
        raise SystemExit(f"{question_id} is missing from {baseline_file.name}.")
    # Use the evidence and verdict from the P04 retrieval test.
    '''
    finding = {
        "claim": "Bolivia's judicial branch is based in La Paz.",
        "verdict": "contradicted",
        "evidence": "The constitutional capital is Sucre, the seat of the judiciary.",
        "source_url": "https://en.wikipedia.org/wiki/Bolivia",
    }
    '''

    load_dotenv(PROJECT_DIR / ".env")
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("Add GROQ_API_KEY to the project's .env file.")

    client = Groq(api_key=api_key)

    finding = find_contradiction(
        client=client,
        model=original["model"],
        '''
        claim="Bolivia's judicial branch is based in La Paz.",
        query="Bolivia seat of the judiciary",
        '''
        claim = args.claim,
        query = args.query,
    )

    if finding is None:
        raise SystemExit("No contradiction found in the top five excerpts. Revision skipped.")

    print(f"Contradiction found at rank {finding['rank']}: {finding['source_url']}")

    response = client.chat.completions.create(
        model=original["model"],
        messages=[
            {
                "role": "system",
                "content": (
                    "Revise the original answer using the verification finding. "
                    "Remove the contradicted detail, preserve the facts that "
                    "answer the question, and avoid adding new facts. "
                    "Return only the revised answer."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question: {original['question']}\n"
                    f"Original answer: {original['raw_answer']}\n"
                    f"Contradicted claim: {finding['claim']}\n"
                    f"Evidence: {finding['evidence']}"
                ),
            },
        ],
        temperature=0,
    )
    revised_answer = (response.choices[0].message.content or "").strip()
    if not revised_answer:
        raise SystemExit("Groq returned an empty revised answer.")

    result = {
        "id": "P04",
        "question": original["question"],
        "original_answer": original["raw_answer"],
        "verification": finding,
        "revised_answer": revised_answer,
        "model": response.model,
    }
    #output_file = RESULTS_DIR / "revised_P04_live.json"
    output_file = RESULTS_DIR / f"revised_{question_id}_live.json"
    output_file.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Original: {original['raw_answer']}")
    print(f"Revised:  {revised_answer}")
    #print("Saved to results/revised_P04_live.json")
    print(f"Saved to {output_file.relative_to(PROJECT_DIR)}")


if __name__ == "__main__":
    main()