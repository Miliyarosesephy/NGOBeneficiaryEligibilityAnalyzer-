import joblib
import os
import pandas as pd
from .trainer import preprocess

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../models"))

def load_model(model_type: str = "decision_tree"):
    model_path = os.path.join(MODEL_DIR, f"{model_type}.joblib")
    if not os.path.exists(model_path):
        raise FileNotFoundError("Trained model not found. Train the model first.")
    return joblib.load(model_path)

def predict(input_data: dict, model_type: str = "decision_tree"):
    model = load_model(model_type)
    df = pd.DataFrame([input_data])
    df_processed = preprocess(df)
    # Handle cases where the model may have been trained on a single class.
    proba = model.predict_proba(df_processed)
    if proba.shape[1] == 1:
        # Only one class present; take the probability of that class.
        prob = proba[:, 0][0]
    else:
        # Standard binary classification: probability of the positive class (index 1).
        prob = proba[:, 1][0]
    prediction = "Eligible" if prob >= 0.5 else "Not Eligible"
    return {"prediction": prediction, "confidence": round(prob, 2)}
