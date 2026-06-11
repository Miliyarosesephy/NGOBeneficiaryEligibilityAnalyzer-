import os
import joblib
import pandas as pd
from sklearn.preprocessing import LabelEncoder

def main():
    print("=== NGO Beneficiary Offline Eligibility Predictor ===")
    
    # 1. Load the original dataset to fit the encoders exactly as in training
    csv_path = "dataset/beneficiaries.csv"
    if not os.path.exists(csv_path):
        print(f"Error: Original dataset not found at {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    
    # Fit separate encoders for consistency
    emp_encoder = LabelEncoder().fit(df["EmploymentStatus"])
    edu_encoder = LabelEncoder().fit(df["EducationLevel"])
    dis_encoder = LabelEncoder().fit(df["DisabilityStatus"])
    elig_encoder = LabelEncoder().fit(df["Eligibility"])
    
    # 2. Load the trained model
    model_path = "model/model.pkl"
    if not os.path.exists(model_path):
        print(f"Error: Model file not found at {model_path}. Please run train_model.py first.")
        return
        
    model = joblib.load(model_path)
    print("Model loaded successfully.")
    
    # 3. Get user input
    try:
        print("\nEnter applicant details:")
        age = int(input("Age: "))
        income = float(input("Family Income: "))
        family_members = int(input("Number of Family Members: "))
        
        print(f"Employment Status options: {list(emp_encoder.classes_)}")
        emp_status = input("Employment Status: ").strip()
        
        print(f"Education Level options: {list(edu_encoder.classes_)}")
        edu_level = input("Education Level: ").strip()
        
        print(f"Disability Status options: {list(dis_encoder.classes_)}")
        dis_status = input("Disability Status: ").strip()
        
        # Transform inputs
        emp_encoded = emp_encoder.transform([emp_status])[0]
        edu_encoded = edu_encoder.transform([edu_level])[0]
        dis_encoded = dis_encoder.transform([dis_status])[0]
        
        # Predict
        features = [[age, income, family_members, emp_encoded, edu_encoded, dis_encoded]]
        pred_encoded = model.predict(features)[0]
        
        # Retrieve class label
        pred_label = elig_encoder.inverse_transform([pred_encoded])[0]
        
        # Calculate confidence/probability if available
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(features)[0]
            confidence = proba[pred_encoded]
            print(f"\nPrediction: {pred_label}")
            print(f"Confidence: {confidence * 100:.1f}%")
        else:
            print(f"\nPrediction: {pred_label}")
            
    except Exception as e:
        print(f"\nError processing input or predicting: {str(e)}")

if __name__ == "__main__":
    main()
