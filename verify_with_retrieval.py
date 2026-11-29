import argparse
import html
import os
import re
from pathlib import Path
from urllib.error import URLError
from urllib.parse import quote

from dotenv import load_dotenv
from groq import Groq, GroqError

from retrieve_evidence import ARTICLE_URL, search_wikipedia
from verify_claim import verify_claim

PROJECT_DIR = Path(__file__).resolve().parent

def find_contradiction(client, model, claim, query):
    pages = search_wikipedia(query, limit=5)

    for rank, page in enumerate(pages, start=1):
        raw_excerpt = page.get("excerpt") or ""
        excerpt = html.unescape(re.sub(r"<[^>]+>", "", raw_excerpt)).strip()
        if not excerpt:
            continue

        verdict = verify_claim(client, model, claim, excerpt)
        if verdict == "contradicted":
            return {
                "claim": claim,
                "query": query,
                "verdict": verdict,
                "evidence": excerpt,
                "source_url": ARTICLE_URL + quote(page["key"], safe=""),
                "rank": rank,
            }

    return None

def main():
    parser = argparse.ArgumentParser(
        description="Search Wikipedia and verify a claim against each excerpt."
    )
    parser.add_argument("--claim", required=True, help="The claim to verify.")
    parser.add_argument("--query", required=True, help="Wikipedia search terms.")
    args = parser.parse_args()

    claim = args.claim.strip()
    query = args.query.strip()
    if not claim or not query:
        parser.error("Both --claim and --query must contain text.")

    load_dotenv(PROJECT_DIR / ".env")
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        parser.error("Add GROQ_API_KEY to the .env file in the project folder.")

    model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    client = Groq(api_key=api_key)

    try:
        pages = search_wikipedia(query, limit=5)
    except (URLError, TimeoutError) as error:
        parser.exit(1, f"Wikipedia search failed: {error}\n")

    if not pages:
        print("Wikipedia returned no results.")
        return

    failed = False

    for rank, page in enumerate(pages, start=1):
        source_url = ARTICLE_URL + quote(page["key"], safe="")
        raw_excerpt = page.get("excerpt") or ""
        excerpt = html.unescape(re.sub(r"<[^>]+>", "", raw_excerpt)).strip()

        print(f"{rank}. {page['title']}")
        print(f"Source: {source_url}")

        if not excerpt:
            print("Skipped: No search excerpt available.\n")
            continue

        print(f"Excerpt: {excerpt}")
        try:
            verdict = verify_claim(client, model, claim, excerpt)
            print(f"Verdict: {verdict}\n")
        except (GroqError, ValueError) as error:
            failed = True
            print(f"Verification failed: {error}\n")

    if failed:
        parser.exit(1, "One or more excerpts could not be verified.\n")


if __name__ == "__main__":
    main()