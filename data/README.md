# Data

The project dataset is collected from the public GIS Stack Exchange API.

## Dataset collection

Run locally:

```bash
python -m src.collect_data --pages 100 --output data/gis_questions.csv
```

Each API page contains up to 100 questions. Therefore, 100 pages requests up to 10,000 questions. The collector:
- retrieves the newest GIS questions first;
- keeps the question title, raw HTML body, original tags and selected metadata;
- removes duplicate question IDs;\n- splits requests into date windows so no individual API query exceeds Stack Exchange's 25-page pagination limit;
- respects API backoff instructions and retries temporary request failures;
- stops early if the API reports that no more pages are available.

The resulting dataset is a recent-question sample, not a random sample of all GIS Stack Exchange history. There is therefore a recency bias in the analysis and modelling should use a time-based train/test split when evaluating future-question prediction.

## Collect using GitHub Actions

1. Open the repository's **Actions** tab.
2. Select **Collect GIS Stack Exchange dataset**.
3. Choose **Run workflow**.
4. Leave **pages** at `100` to request up to 10,000 questions.
5. Start the workflow and wait for both collection and commit steps to finish.
6. Check the run log for the final number saved, then confirm `data/gis_questions.csv` is updated in the repository.

You can use a smaller page count for a quick test. The workflow commits the generated CSV to the repository. The CSV is deliberately ignored by the normal local Git rules, so the workflow uses a forced add for this dataset.

## Data handling notes

The body is stored as raw HTML so the original API response is preserved. HTML cleaning, duplicate-text checks, missing-value checks and tag-frequency analysis belong in the reproducible notebook or preprocessing pipeline. Do not use the true tags, score, view count or answer count as text-model input features.

Before publishing or redistributing the dataset, check the current Stack Exchange API terms, quota guidance and attribution requirements. Do not commit API keys or other secrets.
