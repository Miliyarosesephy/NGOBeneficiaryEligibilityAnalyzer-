# NGO Beneficiary Eligibility Analyzer 🤖

An AI-powered web and command-line system designed for Non-Governmental Organizations (NGOs) to automatically evaluate and predict candidate eligibility for various support programs (e.g., educational scholarships, food assistance, medical aid).

---

## 🌟 Features Implemented

1. **Beneficiary Dataset Creation & Exploration**:
   - A seeded SQL database containing demographic metrics: Age, Family Income, Family Members, Employment Status, Education Level, and Disability Status.
   - Comprehensive exploratory metrics including Total Records, Eligible/Not Eligible counts, and Average Income.
2. **Modern Analytics Dashboard**:
   - Interactive UI displaying high-fidelity visual statistics.
   - Real-time Area charts for family income distribution and Bar charts for employment status distribution.
   - Instant database tables showing active applicant registries.
3. **Data Preprocessing Pipeline**:
   - Clean handling of missing values.
   - Consistent Label Encoding mapping for categorical attributes (e.g. Unemployed $\rightarrow$ 3, Graduate $\rightarrow$ 0, Yes $\rightarrow$ 1).
4. **Machine Learning Classifier Training**:
   - Training capabilities for both **Decision Tree** and **Random Forest** classification algorithms.
   - Complete evaluation metrics outputted post-training (Accuracy, Precision, Recall, and a 2x2 Confusion Matrix).
5. **Interactive Eligibility Predictor**:
   - Web form and CLI inputs for real-time inference.
   - Returns prediction outcome (`Eligible` or `Not Eligible`) along with a calculated **Confidence Score**.
6. **Bonus Extensions (Fully Implemented)**:
   - **NGO Analytics Dashboard**: Interactive charts and key performance indicators (KPIs) showing average family incomes and eligibility ratios.
   - **CSV Batch Upload**: Drag-and-drop file uploader that parses CSV data with Pandas, validates schema columns, and persists records directly to the database.
   - **Model Comparison Panel**: Simultaneous dual-training of Decision Tree and Random Forest models with a side-by-side performance table, visual bar charts, and auto-highlighting of the best performing model.

---

## 📦 Submission Contents

| # | Item | Location |
|---|---|---|
| 1 | Source Code | `beneficiary_analyzer/` |
| 2 | Dataset File | `dataset/beneficiaries.csv`, `data/beneficiaries.csv` |
| 3 | Trained Model File | `model/model.pkl`, `models/*.joblib` |
| 4 | README.md | `README.md` (this file) |
| 5 | API Documentation | Section below + live at http://localhost:8000/docs |
| 6 | Project Report | Machine Learning section below |

## 🛠️ Project Setup Instructions

### Prerequisites
- Python 3.8 to 3.11
- Git

### Installation

1. **Clone the Repository**:
   ```bash
   git clone <repository-url>
   cd NGO_Beneficiary_Analyzer
   ```

2. **Set Up Python Environment**:
   It is recommended to run the project using the dependencies specified in `requirements.txt`:
   ```bash
   pip install -r beneficiary_analyzer/requirements.txt
   ```

3. **Train the Baseline Offline Model (Optional)**:
   You can run the offline training script to verify everything is working:
   ```bash
   python train_model.py
   ```

---

## 🚀 Running the Application

This project features a decoupled architecture with a **FastAPI REST Backend** and a **Streamlit GUI Frontend**.

### 1. Launch FastAPI Backend
The backend runs by default on port `8000`. Run the following command:
```bash
python -m uvicorn beneficiary_analyzer.app.main:app --reload --host 127.0.0.1 --port 8000
```

### 2. Launch Streamlit Frontend
Streamlit serves as the web administration dashboard. In a new terminal, run:
```bash
python -m streamlit run beneficiary_analyzer/streamlit_app.py
```
*Access the Web UI at http://localhost:8501.*

### 3. Run Offline CLI Predictor
You can run the interactive CLI predictor directly in your terminal to evaluate candidates:
```bash
python predict.py
```

---

## 📈 Machine Learning Workflow: Core Concepts Explained

### 1. Why is Preprocessing Important?
Raw data is often noisy, incomplete, or contains text descriptions that computers cannot understand directly. 
- **Missing Value Handling**: Fills empty inputs so models don't crash.
- **Label Encoding**: Converts text categories (e.g., "Student", "Undergraduate") into numerical digits (e.g., `2`, `3`) that algorithms can compute.
- **What happens if data is not cleaned?** Outliers, typos, and text columns will cause scikit-learn models to fail during math operations or produce highly inaccurate results.

### 2. How Training & Prediction Differ
- **Training**: The model studies the historical dataset (input features + target eligibility labels) to learn rules and boundaries. This is slow and computationally heavy.
- **Prediction (Inference)**: The model takes *new* unseen data and applies its pre-learned rules to calculate the output class. This is extremely fast (milliseconds).

### 3. Machine Learning Algorithms Used
- **Decision Tree**: Creates a flowchart-like structure of binary choices (e.g., `Income < 150000`). It is simple to visualize and interpret.
- **Random Forest**: An ensemble of multiple Decision Trees voting on the outcome. It provides higher accuracy, reduces overfitting, and yields stable confidence scores.

### 4. Metrics Explained
- **Accuracy**: The percentage of overall correct predictions.
- **Precision**: Out of all predicted "Eligible" applicants, how many were actually eligible (measures false positives).
- **Recall**: Out of all actual eligible applicants, how many did the model find (measures false negatives).

---

## 📝 API Documentation

All API endpoints require OAuth2 authentication. You can authenticate using:
- **Username**: `admin`
- **Password**: `password`

### 1. Get Dataset Records
- **Endpoint**: `GET /beneficiaries`
- **Response**: List of all applicants in the database.

### 2. Get Applicant by ID
- **Endpoint**: `GET /beneficiaries/{id}`
- **Response**: Single applicant record.

### 3. Create Applicant Record
- **Endpoint**: `POST /beneficiaries`
- **Payload**:
  ```json
  {
    "name": "Ravi Kumar",
    "age": 22,
    "family_income": 120000,
    "family_members": 5,
    "employment_status": "Unemployed",
    "education_level": "Undergraduate",
    "disability_status": "No"
  }
  ```

### 4. Update Applicant Record
- **Endpoint**: `PUT /beneficiaries/{id}`
- **Payload**: Same as Create.

### 5. Delete Applicant Record
- **Endpoint**: `DELETE /beneficiaries/{id}`

### 6. Train Model
- **Endpoint**: `POST /train`
- **Payload**: `{"model_type": "decision_tree"}`
- **Response**:
  ```json
  {
    "model_path": "D:\\shifted\\Downloads\\NGO_Beneficiary_Analyzer\\models\\decision_tree.joblib",
    "accuracy": 0.85,
    "precision": 0.88,
    "recall": 0.82,
    "confusion_matrix": [[12, 2], [3, 14]]
  }
  ```

### 7. Predict Eligibility
- **Endpoint**: `POST /predict`
- **Payload**:
  ```json
  {
    "age": 22,
    "family_income": 120000,
    "family_members": 5,
    "employment_status": "Unemployed",
    "education_level": "Undergraduate",
    "disability_status": "No",
    "model_type": "random_forest"
  }
  ```
- **Response**:
  ```json
  {
    "prediction": "Eligible",
    "confidence": 0.89
  }
  ```

### 8. Upload CSV Batch
- **Endpoint**: `POST /beneficiaries/upload`
- **Payload**: Multipart file (`file`).
- **Response**:
  ```json
  {
    "detail": "Successfully imported 15 records from CSV."
  }
  ```
