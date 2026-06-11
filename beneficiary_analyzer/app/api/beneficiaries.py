from fastapi import APIRouter, HTTPException, Depends, UploadFile, File
from typing import List
from ..models import Beneficiary, BeneficiaryCreate
from ..db import get_connection, init_db
from ..auth_oauth import get_current_user
import sqlite3
import pandas as pd
import io

router = APIRouter()

# Ensure DB and table exist at startup (will be called from main)

def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "name": row["name"],
        "age": row["age"],
        "family_income": row["family_income"],
        "family_members": row["family_members"],
        "employment_status": row["employment_status"],
        "education_level": row["education_level"],
        "disability_status": row["disability_status"],
        "eligibility_status": row["eligibility_status"],
    }

@router.get("", response_model=List[Beneficiary])
@router.get("/", response_model=List[Beneficiary])
def get_all(current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM beneficiaries")
    rows = cur.fetchall()
    conn.close()
    return [_row_to_dict(r) for r in rows]

@router.get("/{id}", response_model=Beneficiary)
@router.get("/{id}/", response_model=Beneficiary)
def get_by_id(id: int, current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM beneficiaries WHERE id = ?", (id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    return _row_to_dict(row)

@router.post("", response_model=Beneficiary)
@router.post("/", response_model=Beneficiary)
def create(beneficiary: BeneficiaryCreate, current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO beneficiaries (name, age, family_income, family_members, employment_status, education_level, disability_status, eligibility_status) VALUES (?,?,?,?,?,?,?,?)",
        (
            beneficiary.name,
            beneficiary.age,
            beneficiary.family_income,
            beneficiary.family_members,
            beneficiary.employment_status,
            beneficiary.education_level,
            beneficiary.disability_status,
            "Unknown",
        ),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, **beneficiary.model_dump(), "eligibility_status": "Unknown"}

@router.put("/{id}", response_model=Beneficiary)
@router.put("/{id}/", response_model=Beneficiary)
def update(id: int, beneficiary: BeneficiaryCreate, current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE beneficiaries SET name = ?, age = ?, family_income = ?, family_members = ?, employment_status = ?, education_level = ?, disability_status = ?, eligibility_status = ? WHERE id = ?",
        (
            beneficiary.name,
            beneficiary.age,
            beneficiary.family_income,
            beneficiary.family_members,
            beneficiary.employment_status,
            beneficiary.education_level,
            beneficiary.disability_status,
            "Unknown",
            id,
        ),
    )
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    conn.commit()
    conn.close()
    return {"id": id, **beneficiary.model_dump(), "eligibility_status": "Unknown"}

@router.delete("/{id}")
@router.delete("/{id}/")
def delete(id: int, current_user: dict = Depends(get_current_user)):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM beneficiaries WHERE id = ?", (id,))
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    conn.commit()
    conn.close()
    return {"detail": "Deleted"}

@router.post("/upload")
@router.post("/upload/")
def upload_csv(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")
    
    try:
        content = file.file.read()
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse CSV: {str(e)}")
    
    # Required columns
    required_cols = ["name", "age", "family_income", "family_members", "employment_status", "education_level", "disability_status"]
    
    # Normalize column names in CSV
    col_mapping = {col.lower().replace(" ", "_"): col for col in df.columns}
    missing = []
    for req in required_cols:
        if req not in col_mapping:
            missing.append(req)
            
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing required columns in CSV: {', '.join(missing)}")
    
    # Clean the dataframe: rename columns to standard snake_case
    df = df.rename(columns={col_mapping[req]: req for req in required_cols if req in col_mapping})
    
    # Check if eligibility_status exists, otherwise default to "Unknown"
    eligibility_col = col_mapping.get("eligibility_status") or col_mapping.get("eligibility")
    if eligibility_col:
        df = df.rename(columns={eligibility_col: "eligibility_status"})
    else:
        df["eligibility_status"] = "Unknown"
        
    conn = get_connection()
    cur = conn.cursor()
    success_count = 0
    for idx, row in df.iterrows():
        try:
            name_val = str(row["name"])
            age_val = int(row["age"])
            income_val = float(row["family_income"])
            members_val = int(row["family_members"])
            emp_val = str(row["employment_status"])
            edu_val = str(row["education_level"])
            dis_val = str(row["disability_status"])
            elig_val = str(row["eligibility_status"])
            
            cur.execute(
                "INSERT INTO beneficiaries (name, age, family_income, family_members, employment_status, education_level, disability_status, eligibility_status) VALUES (?,?,?,?,?,?,?,?)",
                (name_val, age_val, income_val, members_val, emp_val, edu_val, dis_val, elig_val)
            )
            success_count += 1
        except Exception:
            continue
            
    conn.commit()
    conn.close()
    return {"detail": f"Successfully imported {success_count} records from CSV."}
