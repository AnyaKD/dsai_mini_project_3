# GIS Tag Intelligence

**DSAI Mini Project 3 – Predicting GIS Stack Exchange tags using machine learning and large language models.**

This project looks at whether machine learning can suggest relevant tags for GIS Stack Exchange questions based on the title and body of the question. Choosing the right tags can be difficult, especially for users who are unfamiliar with GIS software, tools and terminology. The aim is to help users find suitable tags so their questions can reach the right community.

A question can have more than one tag, so this is a **multi-label classification** problem.

**Project status:** Data collection, exploratory analysis, modelling, LLM comparison and dashboard deployment have been completed.

- [Open the GIS Tag Intelligence dashboard](https://dsaiminiproject3-4ogtlvbreusv3wddcdypvf.streamlit.app/)
- [Start with notebook 01 – Project workflow](notebooks/01_project_workflow.ipynb)

## Research questions

1. How well can machine learning models predict tags from question titles?
2. Does including the question body improve the results?
3. Can the number of text features be reduced without reducing performance?
4. How does a locally running LLM compare with traditional machine learning?
5. Can the trained model be used in an interactive dashboard?

## Dataset

The dataset contains 10,000 public questions collected from [GIS Stack Exchange](https://gis.stackexchange.com/) using the [Stack Exchange API](https://api.stackexchange.com/docs).

| Dataset summary | Value |
|---|---:|
| Questions | 10,000 |
| Columns | 8 |
| Date range | 13 September 2023 – 14 December 2026 |
| Different tags | 1,789 |
| Total tag assignments | 31,615 |
| Average tags per question | 3.16 |
| Tags selected for modelling | 20 |

The original dataset is stored in [data/gis_questions.csv](data/gis_questions.csv). The question titles and bodies are the model inputs, and the existing tags are the targets. The data required preparation because the question bodies contain HTML, the tags contain multiple values separated by a pipe character, and there is a large imbalance between common and rare tags.

## Project workflow

1. Collect and inspect the GIS Stack Exchange questions.
2. Check data quality, explore tag frequency, and clean question text.
3. Sort the questions by date and create a chronological 80/20 training and testing split.
4. Select the 20 most common tags from the training data. After filtering questions without any of the selected tags, 6,714 training questions and 1,625 testing questions remain.
5. Convert question text into numerical features using TF-IDF.
6. Train and compare Logistic Regression, Linear SVM and Complement Naive Bayes.
7. Tune the SVM, compare title-only and title-plus-body models, and test feature selection from 10,000 to 5,000 features.
8. Compare the Linear SVM with Llama 3.2 (3B) running locally through Ollama.
9. Save the trained model and deploy a Streamlit dashboard.

## Notebook guide

| Notebook | Description |
|---|---|
| [01 – Project workflow](notebooks/01_project_workflow.ipynb) | Introduction, research questions and guide to the project. No code to run. |
| [02 – Exploratory data analysis](notebooks/02_exploratory_data_analysis.ipynb) | Data quality, tag distributions, text length, dates and HTML cleaning. |
| [03 – Data preparation and modelling](notebooks/03_data_preparation_and_modelling.ipynb) | Text preparation, tag selection, model training, tuning, feature selection, evaluation, LLM comparison and model saving. |
| [04 – Model saving and deployment](notebooks/04_model_saving_and_deployment.ipynb) | Loads and tests the saved model and links to the deployed dashboard. |

## Model results

### Traditional machine learning

Results from the full test set of 1,625 questions:

| Model | Precision | Recall | Micro F1 | Macro F1 |
|---|---:|---:|---:|---:|
| Logistic Regression (title) | 0.881 | 0.496 | 0.635 | 0.353 |
| Linear SVM (title) | 0.830 | 0.607 | 0.701 | 0.517 |
| Complement Naive Bayes (title) | 0.721 | 0.539 | 0.617 | 0.378 |
| Linear SVM (title + body, 10,000 features) | 0.840 | 0.663 | 0.741 | **0.553** |
| Linear SVM (title + body, 5,000 selected features) | 0.845 | 0.665 | **0.744** | 0.548 |

Including the question body improved the Linear SVM's micro F1 from 0.701 to 0.741. Feature selection using SelectKBest and chi-squared reduced the number of features by half and slightly improved micro F1 to 0.744, although macro F1 decreased slightly.

### LLM comparison

Llama 3.2 (3B) was prompted to recommend up to three tags from the same list of 20 tags. The following results are based on a sample of 50 test questions, using the same questions for both approaches.

| Model | Precision | Recall | Micro F1 | Macro F1 |
|---|---:|---:|---:|---:|
| Linear SVM (normal predictions) | 0.765 | 0.574 | 0.655 | 0.483 |
| Linear SVM (top 3 tags) | 0.413 | 0.912 | 0.569 | 0.486 |
| Llama 3.2 (3B) | 0.398 | 0.662 | 0.497 | 0.341 |

The Linear SVM performed better overall in this small comparison. The LLM was tested as an alternative approach, rather than combined with the SVM.

## Dashboard

[GIS Tag Intelligence – Streamlit Community Cloud](https://dsaiminiproject3-4ogtlvbreusv3wddcdypvf.streamlit.app/)

The dashboard uses the Linear SVM trained on the title and body with 10,000 TF-IDF features (micro F1: 0.741, macro F1: 0.553). The 5,000-feature model was a separate experiment and is not the saved dashboard model.

Enter a GIS question title and optional details, then select **Recommend tags**. The dashboard displays the suggested tags and their model scores. These scores are ranking scores, not probabilities. The suggestions should be treated as recommendations rather than authoritative tags.

## Repository layout

```text
dsai_mini_project_3/
├── README.md
├── app.py
├── requirements.txt
├── data/
│   ├── README.md
│   └── gis_questions.csv
├── models/
│   └── gis_tag_model.joblib
├── notebooks/
│   ├── 01_project_workflow.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   ├── 03_data_preparation_and_modelling.ipynb
│   └── 04_model_saving_and_deployment.ipynb
├── src/
│   ├── collect_data.py
│   ├── train.py
│   └── predict.py
└── .streamlit/
    └── config.toml
```

The `src` folder contains the original collection and starter modelling scripts. The final analysis and model experiments are documented in the notebooks.

## Running the project locally

Clone or download the repository and open a command prompt in the project folder. Python 3.11 is recommended.

Install the dependencies into your project environment:

```bash
python -m pip install -r requirements.txt
python -m pip install beautifulsoup4
```

BeautifulSoup is used in the analysis notebooks to clean the HTML question bodies.

To open the notebooks, run:

```bash
cd notebooks
jupyter notebook
```

Start with notebook 01 and work through the notebooks in order. To repeat the LLM experiment in notebook 03, Ollama must be running locally with the `llama3.2:3b` model installed.

To run the dashboard, open a command prompt from the repository root and run:

```bash
streamlit run app.py
```

The saved model, vectoriser and 20 tags are already included in `models/gis_tag_model.joblib`, so there is no need to retrain the model or install Ollama to run the dashboard. The requirements list specifies minimum package versions rather than exact versions; for loading the saved model, compatible scikit-learn versions are needed.

For further details about collecting the questions, see the [data README](data/README.md). The original dataset is already included, so recollection is not needed to run the analysis. Collecting again may produce a different dataset and different results.

## Limitations and future work

- Only 20 of the 1,789 tags are included in the models. Questions without any of those tags were excluded from the training and test sets.
- The data is a recent-question sample, not a random sample of all GIS Stack Exchange questions.
- Some tags are much harder to predict than others, as reflected in the lower macro F1 scores.
- The LLM comparison used only 50 questions. The top-three SVM always returns three tags, whereas the LLM can return fewer.
- Truncated SVD, sentence embeddings and tree or boosting models were originally considered but not tested.
- Future work could include more tags, a larger LLM comparison and testing on new questions.

## Data source and responsible use

The questions and their original tags come from the GIS Stack Exchange community. When reusing or redistributing the data, follow Stack Exchange's terms and applicable attribution requirements. Do not commit API keys or other credentials. This project is a research and learning prototype.

## Conclusion

The project showed that traditional machine learning can be effective for suggesting GIS tags. Including both the title and body improved the results, and feature selection reduced the number of features without a substantial loss in performance. The Linear SVM achieved better results than the local LLM in the initial comparison and was used to build the deployed tag recommendation dashboard.
