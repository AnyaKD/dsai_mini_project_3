# Data

The collector writes a CSV here. Generated data files are ignored by Git so that large or frequently refreshed datasets are not committed.

Run:

```bash
python -m src.collect_data --pages 10 --output data/gis_questions.csv
```

The CSV contains question ID, title, body, tags and selected descriptive metadata. Keep the collection date and API query parameters in your project notes. Review Stack Exchange API quotas, attribution rules and current terms before sharing data.


## Collect from GitHub Actions

A manual workflow is provided so the API request runs on a GitHub-hosted runner:

1. Open the repository's **Actions** tab.
2. Select **Collect GIS Stack Exchange sample**.
3. Choose **Run workflow** and leave pages at `1` for the first 100-question sample.
4. Open the run and watch the **Collect GIS questions** and **Commit sample dataset** steps.
5. On success, `data/gis_questions.csv` will appear in the repository.

The workflow requests write permission only for repository contents so it can commit the resulting CSV. Do not put API keys or other secrets in the workflow file.
