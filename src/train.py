"""Train baseline multi-label GIS question tag classifiers."""
import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.multiclass import OneVsRestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import ComplementNB
from sklearn.metrics import f1_score, precision_score, recall_score


def precision_at_k(y_true, scores, k=3):
    top = np.argsort(scores, axis=1)[:, -k:]
    hits = np.take_along_axis(y_true, top, axis=1)
    return float(hits.sum() / (len(y_true) * k))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/gis_questions.csv")
    parser.add_argument("--output-dir", default="models")
    parser.add_argument("--min-tag-count", type=int, default=50)
    parser.add_argument("--max-tags", type=int, default=25)
    parser.add_argument("--text", choices=["title", "title_body"], default="title")
    args = parser.parse_args()

    df = pd.read_csv(args.input).fillna("")
    df = df.drop_duplicates(subset="question_id")
    df["tags_list"] = df["tags"].apply(lambda x: [t for t in str(x).split("|") if t])
    counts = pd.Series([tag for tags in df["tags_list"] for tag in tags]).value_counts()
    candidate_tags = counts[counts >= args.min_tag_count].head(args.max_tags).index.tolist()
    if len(candidate_tags) < 2:
        raise ValueError("Not enough frequent tags. Lower --min-tag-count or collect more data.")

    allowed = set(candidate_tags)
    df["labels"] = df["tags_list"].apply(lambda tags: [t for t in tags if t in allowed])
    df = df[df["labels"].map(len) > 0].copy()
    df["text"] = df["title"].astype(str)
    if args.text == "title_body":
        df["text"] = df["text"] + " " + df["body"].astype(str)

    # Sort chronologically: train on older posts, test on newer posts.
    if "creation_date" in df.columns:
        df = df.sort_values("creation_date")
    split = int(len(df) * 0.8)
    train_df, test_df = df.iloc[:split], df.iloc[split:]
    if len(train_df) == 0 or len(test_df) == 0:
        raise ValueError("Not enough rows for a train/test split.")

    mlb = MultiLabelBinarizer(classes=candidate_tags)
    y_train = mlb.fit_transform(train_df["labels"])
    y_test = mlb.transform(test_df["labels"])
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=2, max_features=50000, stop_words="english")
    x_train = vectorizer.fit_transform(train_df["text"])
    x_test = vectorizer.transform(test_df["text"])

    models = {
        "logistic_regression": OneVsRestClassifier(LogisticRegression(C=2.0, max_iter=1000, class_weight="balanced")),
        "linear_svm": OneVsRestClassifier(LinearSVC(C=1.0, class_weight="balanced")),
        "complement_nb": OneVsRestClassifier(ComplementNB(alpha=0.5)),
    }
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for name, model in models.items():
        model.fit(x_train, y_train)
        decision = model.decision_function(x_test) if hasattr(model, "decision_function") else model.predict_proba(x_test)
        pred = model.predict(x_test)
        row = {
            "model": name,
            "micro_f1": f1_score(y_test, pred, average="micro", zero_division=0),
            "macro_f1": f1_score(y_test, pred, average="macro", zero_division=0),
            "micro_precision": precision_score(y_test, pred, average="micro", zero_division=0),
            "micro_recall": recall_score(y_test, pred, average="micro", zero_division=0),
            "precision_at_3": precision_at_k(y_test, decision, k=min(3, len(candidate_tags))),
        }
        results.append(row)
        joblib.dump({"model": model, "vectorizer": vectorizer, "classes": candidate_tags,
                     "text_mode": args.text}, out / f"{name}.joblib")
        print(f"{name}: micro-F1={row['micro_f1']:.3f}, macro-F1={row['macro_f1']:.3f}")

    pd.DataFrame(results).to_csv(out / "model_metrics.csv", index=False)
    with open(out / "training_metadata.json", "w", encoding="utf-8") as f:
        json.dump({"candidate_tags": candidate_tags, "train_rows": len(train_df),
                   "test_rows": len(test_df), "text_mode": args.text}, f, indent=2)
    print(f"Saved model artefacts and metrics to {out}")


if __name__ == "__main__":
    main()
