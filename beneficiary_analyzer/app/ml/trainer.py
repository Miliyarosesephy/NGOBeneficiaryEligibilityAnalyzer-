import pandas as pd
import os
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
import joblib

MODEL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../models"))
os.makedirs(MODEL_DIR, exist_ok=True)

def load_dataset(csv_path: str) -> pd.DataFrame:
    return pd.read_csv(csv_path)

def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    # Encode categorical columns using a consistent mapping
    cat_mappings = {
        "employment_status": {"Employed": 0, "Retired": 1, "Student": 2, "Unemployed": 3},
        "education_level": {"Graduate": 0, "High School": 1, "Postgraduate": 2, "Undergraduate": 3},
        "disability_status": {"No": 0, "Yes": 1}
    }
    for col, mapping in cat_mappings.items():
        if col in df.columns:
            # Map values, and fill NaNs/unseen with 0
            df[col] = df[col].map(mapping).fillna(0).astype(int)
    return df

def train_model(df: pd.DataFrame, model_type: str = "decision_tree"):
    X = df.drop(columns=["id", "name", "eligibility_status"])
    y = df["eligibility_status"].apply(lambda x: 1 if str(x).lower() == "eligible" else 0)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    if model_type == "random_forest":
        model = RandomForestClassifier(random_state=42)
    else:
        model = DecisionTreeClassifier(random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    metrics = {
        "accuracy": accuracy_score(y_test, y_pred),
        "precision": precision_score(y_test, y_pred, zero_division=0),
        "recall": recall_score(y_test, y_pred, zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, y_pred, labels=[0, 1]).tolist(),
    }
    model_path = os.path.join(MODEL_DIR, f"{model_type}.joblib")
    joblib.dump(model, model_path)
    return metrics, model_path
