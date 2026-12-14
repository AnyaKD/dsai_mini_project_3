"""Load a trained model and return its highest-scoring tags."""
from pathlib import Path
import joblib


def predict_tags(title, body="", model_path="models/logistic_regression.joblib", top_k=5):
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Model not found: {path}. Train the models first.")
    bundle = joblib.load(path)
    text = title
    if bundle.get("text_mode") == "title_body":
        text = f"{title} {body}"
    features = bundle["vectorizer"].transform([text])
    model = bundle["model"]
    scores = model.decision_function(features)[0] if hasattr(model, "decision_function") else model.predict_proba(features)[0]
    ranked = sorted(zip(bundle["classes"], scores), key=lambda item: item[1], reverse=True)
    return ranked[:top_k]
