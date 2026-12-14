"""Collect a sample of public GIS Stack Exchange questions."""
import argparse
import time
import requests
import pandas as pd

API_URL = "https://api.stackexchange.com/2.3/questions"


def collect_questions(pages=10, page_size=100, pause=1.0):
    rows = []
    for page in range(1, pages + 1):
        params = {
            "site": "gis",
            "page": page,
            "pagesize": min(page_size, 100),
            "order": "desc",
            "sort": "creation",
            "filter": "withbody",
        }
        response = requests.get(API_URL, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()
        for item in payload.get("items", []):
            rows.append({
                "question_id": item.get("question_id"),
                "title": item.get("title", ""),
                "body": item.get("body", ""),
                "tags": "|".join(item.get("tags", [])),
                "creation_date": item.get("creation_date"),
                "score": item.get("score"),
                "view_count": item.get("view_count"),
                "answer_count": item.get("answer_count"),
            })
        if not payload.get("has_more"):
            break
        if payload.get("backoff"):
            time.sleep(payload["backoff"])
        else:
            time.sleep(pause)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=10)
    parser.add_argument("--output", default="data/gis_questions.csv")
    args = parser.parse_args()
    df = collect_questions(pages=args.pages)
    if df.empty:
        raise SystemExit("No questions were returned. Check the API response and try again.")
    df.to_csv(args.output, index=False)
    print(f"Saved {len(df):,} questions to {args.output}")


if __name__ == "__main__":
    main()
