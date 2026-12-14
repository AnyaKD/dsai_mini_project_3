# GIS Tag Intelligence

**Predicting GIS Stack Exchange question tags with machine learning, NLP and language models.**

This project explores whether the title (and optionally the body) of a GIS Stack Exchange question can be used to recommend relevant tags. The intended application is a tagging assistant that helps people classify GIS questions so they can be discovered by the right community.

> **Project status:** foundation repository. Dataset collection, exploratory analysis, model training, evaluation and deployment are staged as the next steps. No model performance results are claimed yet.

## Research questions

1. How accurately can traditional machine-learning models predict tags from question titles?
2. Does including the question body improve multi-label classification?
3. How do traditional models compare with semantic embeddings and an LLM-based approach?

## Planned workflow

1. Collect public GIS Stack Exchange questions using the Stack Exchange API.
2. Inspect and clean the data; document missing values, duplicates, label imbalance and rare tags.
3. Define a reproducible set of candidate tags and a time-aware train/test split.
4. Convert text into TF-IDF features; investigate feature selection and Truncated SVD.
5. Train and tune at least three models: One-vs-Rest Logistic Regression, Linear SVM and a tree/boosting baseline.
6. Evaluate with micro-F1, macro-F1, precision, recall and Precision@3.
7. Compare with sentence embeddings and, where an API is available, a constrained LLM baseline.
8. Present findings in a Streamlit dashboard.

## Repository layout

```text
.
├── app.py
├── data/
│   └── README.md
├── models/                 # trained artifacts; not committed until generated
├── notebooks/
│   └── 01_project_workflow.ipynb
├── src/
│   ├── __init__.py
│   ├── collect_data.py
│   ├── train.py
│   └── predict.py
├── requirements.txt
└── .gitignore
```

## Quick start

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Collect a first sample:

```bash
python -m src.collect_data --pages 10 --output data/gis_questions.csv
```

Train the baseline models:

```bash
python -m src.train --input data/gis_questions.csv --output-dir models
```

Run the dashboard:

```bash
streamlit run app.py
```

The dashboard will explain when trained model files are not yet available. It does not fabricate predictions.

## Data source and responsible use

The planned source is the public [GIS Stack Exchange](https://gis.stackexchange.com/) community dataset, accessed through the [Stack Exchange API](https://api.stackexchange.com/docs). Respect API quotas and backoff instructions. Store only fields needed for the analysis and record the collection date and query parameters. Check the platform's current terms and attribution requirements before redistributing collected content.

Do not commit API keys, personal tokens, raw credentials or large data dumps. The API key is optional for this starter collector and should be supplied through an environment variable if used.

## Methodological notes

- This is **multi-label classification**: one question can have several tags.
- Keep the candidate tag vocabulary fixed across comparable model experiments.
- Avoid leakage: actual tags are labels, never input features; do not use post-publication outcomes as predictors.
- Prefer a chronological split when evaluating whether a model generalises to newer questions.
- Report both micro and macro metrics because frequent tags can hide poor performance on less common tags.
- Treat rare-tag filtering as an explicit modelling decision and report what was excluded.
- Compare title-only and title-plus-body experiments separately.

## Deployment

The intended dashboard is Streamlit. Once the model artifacts and dependencies are stable, deploy this repository through [Streamlit Community Cloud](https://streamlit.io/cloud). Add any optional LLM credentials as deployment secrets; never place secrets in source code.

## Academic deliverables

- Reproducible, documented Jupyter notebook
- Dataset exploration and preprocessing decisions
- At least three tuned ML models and a fair comparison
- Embedding/LLM comparison with clearly stated limitations
- 10-minute slide presentation and 5-minute notebook demonstration
- Deployed interactive dashboard

## Licence

A licence has not yet been selected. Add one if you decide how the code and any derived dataset may be reused.
