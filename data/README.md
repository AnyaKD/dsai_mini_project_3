# Data

The collector writes a CSV here. Generated data files are ignored by Git so that large or frequently refreshed datasets are not committed.

Run:

```bash
python -m src.collect_data --pages 10 --output data/gis_questions.csv
```

The CSV contains question ID, title, body, tags and selected descriptive metadata. Keep the collection date and API query parameters in your project notes. Review Stack Exchange API quotas, attribution rules and current terms before sharing data.
