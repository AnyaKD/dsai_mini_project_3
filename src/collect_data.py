"""Collect public GIS Stack Exchange questions for the MP3 dataset."""
import argparse
import time
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://api.stackexchange.com/2.3/questions"
FIELDS = [
    "question_id", "title", "body", "tags", "creation_date",
    "score", "view_count", "answer_count",
]


def collect_questions(pages=10, page_size=100, pause=1.0, max_retries=5):
    """Collect newest questions, respecting API backoff and retrying transient errors."""
    if not 1 <= pages <= 100:
        raise ValueError("pages must be between 1 and 100 (up to 10,000 questions).")

    rows = []
    seen_ids = set()
    session = requests.Session()

    for page in range(1, pages + 1):
        params = {
            "site": "gis",
            "page": page,
            "pagesize": min(page_size, 100),
            "order": "desc",
            "sort": "creation",
            "filter": "withbody",
        }

        for attempt in range(max_retries + 1):
            try:
                response = session.get(API_URL, params=params, timeout=45)
                response.raise_for_status()
                payload = response.json()
                if "error_id" in payload:
                    raise RuntimeError(
                        f"Stack Exchange API error {payload.get('error_id')}: "
                        f"{payload.get('error_message', 'Unknown API error')}"
                    )
                break
            except (requests.RequestException, ValueError) as exc:
                if attempt >= max_retries:
                    raise RuntimeError(f"Could not retrieve API page {page}") from exc
                wait = min(2 ** attempt, 60)
                print(f"Page {page} request failed ({exc}); retrying in {wait}s.")
                time.sleep(wait)

        for item in payload.get("items", []):
            question_id = item.get("question_id")
            if question_id in seen_ids:
                continue
            seen_ids.add(question_id)
            rows.append({
                "question_id": question_id,
                "title": item.get("title", ""),
                "body": item.get("body", ""),
                "tags": "|".join(item.get("tags", [])),
                "creation_date": item.get("creation_date"),
                "score": item.get("score"),
                "view_count": item.get("view_count"),
                "answer_count": item.get("answer_count"),
            })

        print(
            f"Page {page}/{pages}: received {len(payload.get('items', []))} "
            f"questions; {len(rows)} unique collected."
        )

        if not payload.get("has_more"):
            print("The API reported that there are no more pages.")
            break

        # Stack Exchange asks clients to pause when a backoff value is returned.
        time.sleep(max(float(payload.get("backoff", 0)), pause))

    return pd.DataFrame(rows, columns=FIELDS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=10,
                        help="Number of pages (100 questions per page; maximum 100).")
    parser.add_argument("--output", default="data/gis_questions.csv")
    args = parser.parse_args()

    df = collect_questions(pages=args.pages)
    if df.empty:
        raise SystemExit("No questions were returned. Check the API response and try again.")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    print(f"Saved {len(df):,} unique questions to {output}")


if __name__ == "__main__":
    main()
