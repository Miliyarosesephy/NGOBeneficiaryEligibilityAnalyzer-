from fastapi import APIRouter, HTTPException, Depends
from ..models import TrainRequest
from ..ml.trainer import load_dataset, preprocess, train_model
from ..auth_oauth import get_current_user
import os
import pandas as pd
from ..db import get_connection

# NOTE: The training endpoint now loads data from the SQLite database (primary store) instead of the CSV file.
# If the DB is unavailable, it will fall back to the CSV dataset (optional).


router = APIRouter()
DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../data/beneficiaries.csv"))

@router.post("", response_model=dict)
@router.post("/", response_model=dict)
def train(request: TrainRequest, current_user: dict = Depends(get_current_user)):
    # Attempt to load data from SQLite primary store; fall back to CSV if needed
    try:
        conn = get_connection()
        df = pd.read_sql_query("SELECT * FROM beneficiaries", conn)
        conn.close()
    except Exception:
        # SQLite unavailable or table missing – use CSV fallback
        if os.path.exists(DATA_PATH):
            df = load_dataset(DATA_PATH)
        else:
            raise HTTPException(status_code=400, detail="Dataset not found in SQLite or CSV")
    df = preprocess(df)
    metrics, model_path = train_model(df, model_type=request.model_type)
    return {"model_path": model_path, **metrics}
