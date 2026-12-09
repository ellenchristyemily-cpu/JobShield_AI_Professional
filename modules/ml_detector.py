
import os
import joblib


# ============================================================
# 1. MODEL PATH
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "job_scam_model.joblib"
)

LEGACY_MODEL_PATH = os.path.join(
    MODEL_DIR,
    "job_scam_model.pkl"
)

# Prefer the latest trained model.
if os.path.isfile(MODEL_PATH):
    ACTIVE_MODEL_PATH = MODEL_PATH
elif os.path.isfile(LEGACY_MODEL_PATH):
    ACTIVE_MODEL_PATH = LEGACY_MODEL_PATH
else:
    ACTIVE_MODEL_PATH = None


# ============================================================
# 2. LOAD TRAINED MODEL
# ============================================================

model = None
MODEL_LOAD_ERROR = None


def load_model():

    global model, MODEL_LOAD_ERROR

    model = None
    MODEL_LOAD_ERROR = None

    if ACTIVE_MODEL_PATH is None:
        MODEL_LOAD_ERROR = (
            "Trained model not found. "
            "Please run python train_model.py first."
        )
        return False

    try:
        # Only load model files created by a trusted source.
        loaded_model = joblib.load(ACTIVE_MODEL_PATH)

        if not callable(getattr(loaded_model, "predict", None)):
            raise ValueError("Invalid model: predict() is unavailable.")

        if not callable(getattr(loaded_model, "predict_proba", None)):
            raise ValueError(
                "Model does not support predict_proba()."
            )

        if not hasattr(loaded_model, "classes_"):
            raise ValueError("Model classes_ information is missing.")

        classes = list(loaded_model.classes_)

        if 1 not in classes:
            raise ValueError(
                "Fake-job class (1) was not found in the model."
            )

        model = loaded_model
        return True

    except Exception as error:
        MODEL_LOAD_ERROR = str(error)
        model = None
        return False


# Load model when this module is imported.
load_model()


# ============================================================
# 3. MODEL STATUS
# ============================================================

def get_model_status():

    if model is not None:
        return {
            "loaded": True,
            "model_path": ACTIVE_MODEL_PATH,
            "error": None
        }

    return {
        "loaded": False,
        "model_path": ACTIVE_MODEL_PATH,
        "error": MODEL_LOAD_ERROR
    }


# ============================================================
# 4. PREDICT JOB
# ============================================================

def predict_job(job_description):

    if not isinstance(job_description, str):
        raise ValueError(
            "Job advertisement must be text."
        )

    job_description = job_description.strip()

    if not job_description:
        raise ValueError(
            "Please enter a valid job advertisement."
        )

    if model is None:
        raise RuntimeError(
            MODEL_LOAD_ERROR or
            "ML model is unavailable. Please check the model file."
        )

    try:

        # Machine Learning Prediction
        prediction = model.predict(
            [job_description]
        )[0]

        # Prediction Probability
        probabilities = model.predict_proba(
            [job_description]
        )[0]

        classes = list(model.classes_)

        if 1 not in classes:
            raise RuntimeError(
                "Fake-job class (1) was not found."
            )

        fake_index = classes.index(1)

        fake_probability = float(
            probabilities[fake_index]
        ) * 100

        # Classification Result
        if prediction == 1:
            result = "Potentially Fake Job"
        elif prediction == 0:
            result = "Likely Genuine Job"
        else:
            raise RuntimeError(
                "Unexpected prediction class returned by model."
            )

        return (
            result,
            round(fake_probability, 2)
        )

    except (ValueError, RuntimeError):
        raise

    except Exception as error:
        raise RuntimeError(
            f"Job prediction failed: {error}"
        ) from error
