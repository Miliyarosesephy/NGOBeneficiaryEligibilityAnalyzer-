from fastapi import APIRouter, HTTPException, Depends
from ..models import PredictRequest, PredictResponse
from ..ml.predictor import predict
from ..auth_oauth import get_current_user

router = APIRouter()

@router.post("", response_model=PredictResponse)
@router.post("/", response_model=PredictResponse)
def get_prediction(request: PredictRequest, current_user: dict = Depends(get_current_user)):
    try:
        input_data = request.model_dump()
        model_type = input_data.pop("model_type", "decision_tree") or "decision_tree"
        result = predict(input_data, model_type=model_type)
        return result
    except FileNotFoundError as e:
        raise HTTPException(status_code=400, detail=str(e))
