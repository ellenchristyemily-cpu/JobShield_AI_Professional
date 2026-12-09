
import os
import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay,
)


# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "dataset",
    "fake_job_postings.csv",
)

MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "job_scam_model.joblib",
)

CONFUSION_MATRIX_PATH = os.path.join(
    MODEL_DIR,
    "confusion_matrix.png",
)


# ============================================================
# 1. LOAD DATASET
# ============================================================

print("Loading dataset...")

if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

df = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")
print("Total records:", len(df))
print("Columns:", df.columns.tolist())


# ============================================================
# 2. VALIDATE DATASET
# ============================================================

if "fraudulent" not in df.columns:
    raise ValueError(
        "Dataset must contain 'fraudulent' column."
    )

text_columns = [
    "title",
    "company_profile",
    "description",
    "requirements",
    "benefits",
]

available_columns = [
    column
    for column in text_columns
    if column in df.columns
]

if not available_columns:
    raise ValueError(
        "No valid job-description text columns found."
    )

df["fraudulent"] = pd.to_numeric(
    df["fraudulent"],
    errors="coerce",
)

df = df.dropna(
    subset=["fraudulent"]
).copy()

df["fraudulent"] = df["fraudulent"].astype(int)

if not set(df["fraudulent"].unique()).issubset({0, 1}):
    raise ValueError(
        "The fraudulent column must contain only 0 and 1."
    )

if set(df["fraudulent"].unique()) != {0, 1}:
    raise ValueError(
        "Dataset must contain both genuine (0) and fake (1) jobs."
    )


# ============================================================
# 3. PREPARE JOB DESCRIPTION
# ============================================================

for column in available_columns:
    df[column] = df[column].fillna("").astype(str)

df["job_text"] = (
    df[available_columns]
    .agg(" ".join, axis=1)
    .str.strip()
)

df = df[
    df["job_text"].str.len() > 0
].copy()

X = df["job_text"]
y = df["fraudulent"]

print("\nDataset preparation completed!")
print("Genuine jobs:", int((y == 0).sum()))
print("Fake jobs:", int((y == 1).sum()))


# ============================================================
# 4. SPLIT DATASET
# ============================================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)

print("\nDataset split completed!")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))


# ============================================================
# 5. CREATE ML PIPELINE
# ============================================================

model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            stop_words="english",
            max_features=50000,
            ngram_range=(1, 2),
            min_df=2,
            sublinear_tf=True,
        ),
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
        ),
    ),
])


# ============================================================
# 6. TRAIN MODEL
# ============================================================

print("\nTraining Machine Learning Model...")

model.fit(
    X_train,
    y_train,
)

print("Model training completed successfully!")


# ============================================================
# 7. EVALUATE MODEL
# ============================================================

print("\nEvaluating Machine Learning Model...")

predictions = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    predictions,
)

print("\n========== MODEL PERFORMANCE ==========")

print(
    "Accuracy:",
    round(accuracy * 100, 2),
    "%",
)

print("\nClassification Report:")

print(
    classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=[
            "Genuine Job",
            "Fake Job",
        ],
        zero_division=0,
    )
)


# ============================================================
# 8. CONFUSION MATRIX
# ============================================================

cm = confusion_matrix(
    y_test,
    predictions,
    labels=[0, 1],
)

print("\nConfusion Matrix:")
print(cm)

matrix_display = ConfusionMatrixDisplay(
    confusion_matrix=cm,
    display_labels=[
        "Genuine Job",
        "Fake Job",
    ],
)

matrix_display.plot(
    cmap="Blues",
    values_format="d",
)

plt.title(
    "AI-Based Job Scam Detection - Confusion Matrix"
)

plt.tight_layout()


# ============================================================
# 9. SAVE MODEL AND REPORT
# ============================================================

os.makedirs(
    MODEL_DIR,
    exist_ok=True,
)

joblib.dump(
    model,
    MODEL_PATH,
)

plt.savefig(
    CONFUSION_MATRIX_PATH,
    dpi=300,
    bbox_inches="tight",
)

print("\nModel saved successfully!")
print("Model path:", MODEL_PATH)

print(
    "Confusion matrix saved:",
    CONFUSION_MATRIX_PATH,
)

plt.close()

print(
    "\n========== PROJECT MODEL TRAINING COMPLETED =========="
)
