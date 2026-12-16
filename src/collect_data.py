"""Collect public GIS Stack Exchange questions for the MP3 dataset.

Stack Exchange API pagination is limited to 25 pages per query. This
collector works around that by moving backwards through creation-date
windows, restarting pagination at page 1 for each window.
"""
import argparse
import time
from pathlib import Path

import pandas as pd
import requests

API_URL = "https://api.stackexchange.com/2.3/questions"
MAX_PAGES_PER_QUERY = 25
FIELDS = [
    "question_id", "title", "body", "tags", "creation_date",
    "score", "view_count", "answer_count",
]


def collect_questions(pages=100, page_size=100, pause=1.0, max_retries=5):
    """Collect up to pages*page_size newest questions using date windows."""
    if not 1 <= pages <= 100:
        raise ValueError("pages must be between 1 and 100 (up to 10,000 questions).")

    rows = []
    seen_ids = set()
    session = requests.Session()
    pages_done = 0
    todate = None

    while pages_done < pages:
        # A Stack Exchange API query can request at most 25 pages.
        pages_this_window = min(MAX_PAGES_PER_QUERY, pages - pages_done)
        oldest_timestamp_in_window = None
        has_more = True

        for page in range(1, pages_this_window + 1):
            params = {
                "site": "gis",
                "page": page,
                "pagesize": min(page_size, 100),
                "order": "desc",
                "sort": "creation",
                "filter": "withbody",
            }
            if todate is not None:
                params["todate"] = todate

            for attempt in range(max_retries + 1):
                try:
                    response = session.get(API_URL, params=params, timeout=45)
                    if response.status_code >= 400:
                        # A 4xx response is usually a bad request, not transient.
                        if response.status_code < 500:
                            raise RuntimeError(
                                f"Stack Exchange API returned HTTP {response.status_code}: "
                                f"{response.text[:1000]}"
                            )
                        response.raise_for_status()
                    payload = response.json()
                    if "error_id" in payload:
                        raise RuntimeError(
                            f"Stack Exchange API error {payload.get('error_id')}: "
                            f"{payload.get('error_message', 'Unknown API error')}"
                        )
                    break
                except RuntimeError:
                    raise
                except (requests.RequestException, ValueError) as exc:
                    if attempt >= max_retries:
                        raise RuntimeError(
                            f"Could not retrieve page {page} (overall page {pages_done + 1})"
                        ) from exc
                    wait = min(2 ** attempt, 60)
                    print(f"Request failed ({exc}); retrying in {wait}s.")
                    time.sleep(wait)

            items = payload.get("items", [])
            for item in items:
                timestamp = item.get("creation_date")
                if timestamp is not None:
                    oldest_timestamp_in_window = (
                        timestamp if oldest_timestamp_in_window is None
                        else min(oldest_timestamp_in_window, timestamp)
                    )
                question_id = item.get("question_id")
                if question_id in seen_ids:
                    continue
                seen_ids.add(question_id)
                rows.append({
                    "question_id": question_id,
                    "title": item.get("title", ""),
                    "body": item.get("body", ""),
                    "tags": "|".join(item.get("tags", [])),
                    "creation_date": timestamp,
                    "score": item.get("score"),
                    "view_count": item.get("view_count"),
                    "answer_count": item.get("answer_count"),
                })

            pages_done += 1
            print(
                f"API page {page}/{pages_this_window} in date window; "
                f"overall page {pages_done}/{pages}: "
                f"{len(items)} received, {len(rows)} unique collected."
            )

            has_more = bool(payload.get("has_more"))
            if not has_more:
                print("The API reports no more questions in this date window.")
                break

            time.sleep(max(float(payload.get("backoff", 0)), pause))

        if pages_done >= pages or not has_more:
            break

        if oldest_timestamp_in_window is None:
            print("No creation timestamps returned; stopping to avoid a repeated window.")
            break

        # Inclusive boundary deliberately overlaps the next window; question IDs
        # are deduplicated, protecting questions sharing the same timestamp.
        todate = oldest_timestamp_in_window
        print(f"Reached the 25-page API limit; continuing with older questions up to {todate}.")

    return pd.DataFrame(rows, columns=FIELDS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=100,
                        help="Total 100-question pages to collect (maximum 100).")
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
