
"""Streamlit interface for the GIS tag recommendation project."""

from pathlib import Path
import joblib
import streamlit as st
import pandas as pd

# Find the project folder and load the saved model
PROJECT_DIR = Path(__file__).resolve().parent
MODEL_PATH = PROJECT_DIR / "models" / "gis_tag_model.joblib"

st.set_page_config(
    page_title="GIS Tag Intelligence",
    page_icon="🗺️",
    layout="wide"
)

st.title("🗺️ GIS Tag Intelligence")
st.caption(
    "A research prototype for recommending GIS Stack Exchange tags "
    "from question text."
)

# Load the model bundle
if not MODEL_PATH.exists():
    st.error("The trained model file could not be found.")
    st.stop()

try:
    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    vectorizer = bundle["vectorizer"]
    tags = bundle["tags"]
except Exception as exc:
    st.error(f"Could not load the model: {exc}")
    st.stop()

# Sidebar
with st.sidebar:
    st.header("About this prototype")
    st.write(
        "This app uses a Linear SVM trained on public "
        "GIS Stack Exchange questions."
    )
    st.write(
        "It analyses the question title and details to suggest "
        "relevant GIS tags."
    )
    st.write(
        "Predictions are recommendations, not authoritative tags."
    )

# Question input
st.subheader("Enter your GIS question")

title = st.text_input(
    "Question title",
    placeholder="e.g. How do I reproject a layer in QGIS?"
)

body = st.text_area(
    "Question details",
    placeholder="Describe your GIS problem here...",
    height=180
)

# Make predictions
if st.button("Recommend tags", type="primary"):

    if not title.strip():
        st.warning("Enter a question title first.")

    else:
        question_text = title.strip() + " " + body.strip()

        # Convert the question into TF-IDF features
        question_features = vectorizer.transform([question_text])

        # Get model predictions and ranking scores
        predictions = model.predict(question_features)[0]
        scores = model.decision_function(question_features)[0]

        # Keep tags predicted by the model
        suggested_tags = [
            (tags[i], float(scores[i]))
            for i, predicted in enumerate(predictions)
            if predicted == 1
        ]

        # Sort suggestions by model score
        suggested_tags.sort(key=lambda x: x[1], reverse=True)

        st.subheader("Suggested GIS tags")

        if suggested_tags:
            st.write(" · ".join(
                f"`{tag}`" for tag, score in suggested_tags
            ))

            results = pd.DataFrame(
                suggested_tags,
                columns=["Tag", "Model score"]
            )

            st.dataframe(
                results,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info(
                "The model did not identify any tags confidently. "
                "Try adding more detail to your question."
            )

        st.caption(
            "Model scores are ranking scores, not probabilities."
        )

