"""Streamlit interface for the GIS tag recommendation project."""
from pathlib import Path
import streamlit as st
import pandas as pd
from src.predict import predict_tags

st.set_page_config(page_title="GIS Tag Intelligence", page_icon="🗺️", layout="wide")
st.title("🗺️ GIS Tag Intelligence")
st.caption("A research prototype for recommending GIS Stack Exchange tags from question text.")

model_files = {
    "Logistic Regression": "models/logistic_regression.joblib",
    "Linear SVM": "models/linear_svm.joblib",
    "Complement Naive Bayes": "models/complement_nb.joblib",
}
available = {name: path for name, path in model_files.items() if Path(path).exists()}

with st.sidebar:
    st.header("About this prototype")
    st.write("This app uses models trained on public GIS Stack Exchange questions.")
    st.write("Predictions are recommendations, not authoritative tags.")

if not available:
    st.info("The project starter is in place, but trained model files are not yet available.")
    st.code("python -m src.collect_data --pages 10 --output data/gis_questions.csv\npython -m src.train --input data/gis_questions.csv")
    st.stop()

model_name = st.selectbox("Choose a model", list(available))
title = st.text_input("Question title", placeholder="e.g. How do I reproject a layer in QGIS?")
body = st.text_area("Question details (used only by title + body models)", height=140)
if st.button("Recommend tags", type="primary"):
    if not title.strip():
        st.warning("Enter a question title first.")
    else:
        try:
            predictions = predict_tags(title.strip(), body.strip(), available[model_name])
            st.subheader("Suggested tags")
            st.write(" · ".join(f"`{tag}`" for tag, _ in predictions))
            st.caption("Scores are model ranking scores, not calibrated probabilities.")
            st.dataframe(pd.DataFrame(predictions, columns=["Tag", "Model score"]), hide_index=True)
        except Exception as exc:
            st.error(str(exc))

metrics_path = Path("models/model_metrics.csv")
if metrics_path.exists():
    st.divider()
    st.subheader("Model comparison")
    st.dataframe(pd.read_csv(metrics_path), use_container_width=True, hide_index=True)
