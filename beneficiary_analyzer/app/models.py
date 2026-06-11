from pydantic import BaseModel, ConfigDict
from typing import Optional

class BeneficiaryBase(BaseModel):
    name: str
    age: int
    family_income: float
    family_members: int
    employment_status: str
    education_level: str
    disability_status: str
    
    model_config = ConfigDict(from_attributes=True)

class BeneficiaryCreate(BeneficiaryBase):
    pass

class Beneficiary(BeneficiaryBase):
    id: int
    eligibility_status: str

    model_config = ConfigDict(from_attributes=True)

class TrainRequest(BaseModel):
    model_type: str = "decision_tree"  # or "random_forest"

class PredictRequest(BaseModel):
    age: int
    family_income: float
    family_members: int
    employment_status: str
    education_level: str
    disability_status: str
    model_type: Optional[str] = "decision_tree"

class PredictResponse(BaseModel):
    prediction: str
    confidence: float
