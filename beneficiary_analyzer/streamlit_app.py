import streamlit as st
import pandas as pd
import requests
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="NGO Beneficiary Analyzer",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling & Glassmorphism UI
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #00f2fe, #4facfe);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    
    .sub-title {
        font-size: 1.2rem;
        color: #a0aec0;
        margin-bottom: 2rem;
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        backdrop-filter: blur(10px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        transition: transform 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-4px);
        border-color: #00f2fe;
    }
    
    .metric-val {
        font-size: 2.2rem;
        font-weight: 700;
        color: #00f2fe;
    }
    
    .metric-lbl {
        font-size: 0.9rem;
        color: #a0aec0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .login-container {
        max-width: 450px;
        margin: 5% auto;
        padding: 2.5rem;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        backdrop-filter: blur(20px);
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
    }
    
    .tab-header {
        font-size: 1.8rem;
        font-weight: 600;
        color: #ffffff;
        border-bottom: 2px solid #4facfe;
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem;
    }
    
    /* Center the login container */
    div.stButton > button:first-child {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    div.stButton > button:first-child:hover {
        box-shadow: 0 0 15px rgba(0, 242, 254, 0.6);
        transform: scale(1.02);
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Initialize Session State
if "token" not in st.session_state:
    st.session_state.token = None
if "username" not in st.session_state:
    st.session_state.username = None

# Helper functions for API calls with token
def get_auth_headers():
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}

def login(username, password):
    try:
        resp = requests.post(
            f"{API_URL}/auth/token",
            data={"grant_type": "password", "username": username, "password": password}
        )
        if resp.status_code == 200:
            st.session_state.token = resp.json()["access_token"]
            st.session_state.username = username
            st.success(f"Successfully logged in as {username}!")
            st.rerun()
        else:
            st.error("Invalid username or password.")
    except Exception as e:
        st.error(f"Could not connect to authentication server: {e}")

def logout():
    st.session_state.token = None
    st.session_state.username = None
    st.rerun()

# ----------------- UI FLOW -----------------

# Authentication Check
if st.session_state.token is None:
    # Login Page
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 4])
    with col1:
        if os.path.exists("app/static/logo.png"):
            st.image("app/static/logo.png", width=70)
        else:
            st.write("🔒")
    with col2:
        st.markdown("<h2 style='margin: 0; padding: 0;'>Secure Portal Login</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color: #a0aec0; margin-top: 0.2rem;'>NGO Beneficiary Analyzer Portal</p>", unsafe_allow_html=True)
    
    st.write("---")
    
    username = st.text_input("Username", placeholder="e.g. admin")
    password = st.text_input("Password", type="password", placeholder="••••••••")
    
    if st.button("Sign In", use_container_width=True):
        if username and password:
            login(username, password)
        else:
            st.warning("Please fill in both fields.")
    st.markdown('</div>', unsafe_allow_html=True)

else:
    # Sidebar Header
    with st.sidebar:
        if os.path.exists("app/static/logo.png"):
            st.image("app/static/logo.png", use_container_width=True)
        else:
            st.title("NGO Analyzer")
            
        st.write(f"Logged in as **{st.session_state.username}**")
        st.button("Log Out", on_click=logout, type="secondary")
        st.write("---")
        
        st.markdown("### Quick Tips")
        st.info(
            "1. First load or add data in the Dashboard/Beneficiaries tabs.\n"
            "2. Go to the Train Model tab to run decision-tree or random-forest training.\n"
            "3. Finally, predict candidate eligibility in the Eligibility Predictor tab."
        )

    # Main Dashboard Page
    st.markdown("<div class='main-title'>NGO Beneficiary Analyzer</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-title'>State-of-the-art eligibility matching & machine learning analytics</div>", unsafe_allow_html=True)
    
    # Navigation Tabs
    tab_overview, tab_crud, tab_train, tab_predict = st.tabs([
        "📊 Dashboard Overview", 
        "👤 Manage Beneficiaries", 
        "⚙️ Model Training", 
        "🔮 Eligibility Predictor"
    ])
    
    # ----------------- TAB: OVERVIEW -----------------
    with tab_overview:
        st.markdown("<div class='tab-header'>Dashboard Overview</div>", unsafe_allow_html=True)
        
        if st.button("🔄 Refresh Dashboard Data", key="refresh_dash"):
            st.session_state.pop("beneficiaries_df", None)
            
        # Cache data in session state to avoid unnecessary api calls
        if "beneficiaries_df" not in st.session_state:
            try:
                resp = requests.get(f"{API_URL}/beneficiaries/", headers=get_auth_headers())
                if resp.status_code == 200:
                    st.session_state.beneficiaries_df = pd.DataFrame(resp.json())
                else:
                    st.error(f"Failed to fetch data: {resp.status_code} - {resp.text}")
            except Exception as e:
                st.error(f"Failed to load dataset: {e}")
                
        if "beneficiaries_df" in st.session_state and not st.session_state.beneficiaries_df.empty:
            df = st.session_state.beneficiaries_df
            total = len(df)
            eligible = (df["eligibility_status"] == "Eligible").sum()
            not_eligible = (df["eligibility_status"] == "Not Eligible").sum()
            unknown = total - eligible - not_eligible
            avg_income = df["family_income"].mean() if "family_income" in df.columns else 0.0
            
            # Metric Columns
            c1, c2, c3, c4, c5 = st.columns(5)
            with c1:
                st.markdown(f"<div class='metric-card'><div class='metric-val'>{total}</div><div class='metric-lbl'>Total Records</div></div>", unsafe_allow_html=True)
            with c2:
                st.markdown(f"<div class='metric-card'><div class='metric-val' style='color:#00e676;'>{eligible}</div><div class='metric-lbl'>Eligible</div></div>", unsafe_allow_html=True)
            with c3:
                st.markdown(f"<div class='metric-card'><div class='metric-val' style='color:#ff5252;'>{not_eligible}</div><div class='metric-lbl'>Not Eligible</div></div>", unsafe_allow_html=True)
            with c4:
                st.markdown(f"<div class='metric-card'><div class='metric-val' style='color:#ffd700;'>{unknown}</div><div class='metric-lbl'>Pending Analysis</div></div>", unsafe_allow_html=True)
            with c5:
                st.markdown(f"<div class='metric-card'><div class='metric-val' style='color:#00f2fe;'>${avg_income:,.0f}</div><div class='metric-lbl'>Avg Family Income</div></div>", unsafe_allow_html=True)
                
            st.write("---")
            
            col_chart1, col_chart2 = st.columns(2)
            with col_chart1:
                st.subheader("Family Income Distribution ($)")
                income_df = df.copy()
                income_df = income_df.sort_values(by="family_income").reset_index(drop=True)
                st.area_chart(income_df["family_income"])
                
            with col_chart2:
                st.subheader("Employment Status Breakdown")
                emp_counts = df["employment_status"].value_counts()
                st.bar_chart(emp_counts)
                
            st.subheader("Active Beneficiary Database View")
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No records found. Click the Refresh button or add records under the Manage Beneficiaries tab.")
            
    # ----------------- TAB: CRUD -----------------
    with tab_crud:
        st.markdown("<div class='tab-header'>Manage Beneficiaries</div>", unsafe_allow_html=True)
        
        col_form, col_list = st.columns([2, 3])
        
        with col_form:
            st.subheader("Add New Beneficiary")
            with st.form("add_beneficiary_form", clear_on_submit=True):
                name = st.text_input("Full Name", placeholder="e.g. Alice Cooper")
                age = st.number_input("Age", min_value=0, max_value=120, value=35)
                family_income = st.number_input("Monthly/Annual Income ($)", min_value=0.0, value=45000.0)
                family_members = st.number_input("Number of Family Members", min_value=1, max_value=25, value=4)
                employment_status = st.selectbox("Employment Status", ["Employed", "Unemployed", "Retired", "Student"])
                education_level = st.selectbox("Education Level", ["High School", "Undergraduate", "Graduate", "Postgraduate"])
                disability_status = st.selectbox("Disability Status", ["No", "Yes"])
                
                submitted = st.form_submit_button("Add Record")
                if submitted:
                    if name:
                        payload = {
                            "name": name,
                            "age": age,
                            "family_income": family_income,
                            "family_members": family_members,
                            "employment_status": employment_status,
                            "education_level": education_level,
                            "disability_status": disability_status
                        }
                        try:
                            resp = requests.post(f"{API_URL}/beneficiaries/", json=payload, headers=get_auth_headers())
                            if resp.status_code == 200:
                                st.success(f"Record for '{name}' added successfully!")
                                # Invalidate cache
                                st.session_state.pop("beneficiaries_df", None)
                                st.rerun()
                            else:
                                st.error(f"Failed to save record: {resp.text}")
                        except Exception as e:
                            st.error(f"Network error: {e}")
                    else:
                        st.warning("Please enter a name.")
            
            st.write("---")
            st.subheader("📥 CSV Batch Upload")
            uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])
            if uploaded_file is not None:
                if st.button("Upload CSV", key="upload_csv_btn"):
                    with st.spinner("Uploading and importing CSV records..."):
                        try:
                            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "text/csv")}
                            resp = requests.post(f"{API_URL}/beneficiaries/upload/", files=files, headers=get_auth_headers())
                            if resp.status_code == 200:
                                st.success(resp.json().get("detail", "CSV uploaded successfully!"))
                                st.session_state.pop("beneficiaries_df", None)
                                st.rerun()
                            else:
                                st.error(f"Upload failed: {resp.text}")
                        except Exception as e:
                            st.error(f"Network error: {e}")
                        
        with col_list:
            st.subheader("Existing Records Actions")
            if "beneficiaries_df" in st.session_state and not st.session_state.beneficiaries_df.empty:
                df = st.session_state.beneficiaries_df
                # Dropdown to select beneficiary for deletion/viewing
                ben_selection = st.selectbox(
                    "Select a Beneficiary",
                    options=df["id"].tolist(),
                    format_func=lambda x: f"ID {x} - {df[df['id']==x]['name'].values[0]}"
                )
                
                selected_row = df[df["id"] == ben_selection].iloc[0]
                st.write(f"**Age:** {selected_row['age']} | **Income:** ${selected_row['family_income']:.2f} | **Members:** {selected_row['family_members']}")
                st.write(f"**Employment:** {selected_row['employment_status']} | **Education:** {selected_row['education_level']} | **Disability:** {selected_row['disability_status']}")
                
                if st.button("🗑️ Delete Selected Beneficiary", type="secondary"):
                    try:
                        resp = requests.delete(f"{API_URL}/beneficiaries/{ben_selection}", headers=get_auth_headers())
                        if resp.status_code == 200:
                            st.success("Record deleted successfully!")
                            st.session_state.pop("beneficiaries_df", None)
                            st.rerun()
                        else:
                            st.error(f"Delete failed: {resp.text}")
                    except Exception as e:
                        st.error(f"Network error: {e}")
            else:
                st.info("No active records to display or modify.")

    # ----------------- TAB: TRAINING -----------------
    with tab_train:
        st.markdown("<div class='tab-header'>Model Training Panel</div>", unsafe_allow_html=True)
        
        st.markdown(
            "Select a machine learning algorithm to train on the current beneficiary data. "
            "The training process will automatically load records from the database, pre-process categories, and save the binary model for predictions."
        )
        
        model_selection = st.radio("Choose Model Type", ["decision_tree", "random_forest"], index=0, horizontal=True)
        
        if st.button("🚀 Train Selection", key="train_btn_action"):
            with st.spinner("Processing dataset and optimizing parameters..."):
                try:
                    resp = requests.post(f"{API_URL}/train/", json={"model_type": model_selection}, headers=get_auth_headers())
                    if resp.status_code == 200:
                        st.success("Model trained successfully!")
                        st.json(resp.json())
                    else:
                        st.error(f"Training failed: {resp.status_code} - {resp.text}")
                except Exception as e:
                    st.error(f"Could not connect to train endpoint: {e}")

        st.write("---")
        st.subheader("📊 Model Comparison Dashboard")
        st.markdown("Train and compare both the Decision Tree and Random Forest classifiers simultaneously to select the best performer.")
        
        if st.button("🔄 Run Model Comparison", key="run_model_comparison_btn"):
            with st.spinner("Training and comparing both models..."):
                try:
                    dt_resp = requests.post(f"{API_URL}/train/", json={"model_type": "decision_tree"}, headers=get_auth_headers())
                    rf_resp = requests.post(f"{API_URL}/train/", json={"model_type": "random_forest"}, headers=get_auth_headers())
                    
                    if dt_resp.status_code == 200 and rf_resp.status_code == 200:
                        dt_metrics = dt_resp.json()
                        rf_metrics = rf_resp.json()
                        
                        # Prepare data for display
                        comparison_data = {
                            "Metric": ["Accuracy", "Precision", "Recall"],
                            "Decision Tree": [dt_metrics.get("accuracy", 0.0), dt_metrics.get("precision", 0.0), dt_metrics.get("recall", 0.0)],
                            "Random Forest": [rf_metrics.get("accuracy", 0.0), rf_metrics.get("precision", 0.0), rf_metrics.get("recall", 0.0)]
                        }
                        comp_df = pd.DataFrame(comparison_data)
                        st.table(comp_df.set_index("Metric"))
                        
                        # Determine best model
                        dt_acc = dt_metrics.get("accuracy", 0.0)
                        rf_acc = rf_metrics.get("accuracy", 0.0)
                        
                        best_model = "Decision Tree" if dt_acc >= rf_acc else "Random Forest"
                        best_acc = max(dt_acc, rf_acc)
                        
                        st.markdown(
                            f"""
                            <div style="background-color: rgba(0, 242, 254, 0.08); border: 1px solid #00f2fe; border-radius: 12px; padding: 1.5rem; text-align: center; margin-top: 1rem; margin-bottom: 1.5rem;">
                                <h3 style="color: #00f2fe; margin: 0;">🏆 BEST PERFORMING MODEL: {best_model.upper()}</h3>
                                <p style="font-size: 1.1rem; margin: 0.5rem 0 0 0; color: white;">Accuracy: <b>{best_acc * 100:.1f}%</b></p>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                        
                        st.write("### Metrics Visual Comparison")
                        chart_data = pd.DataFrame({
                            "Decision Tree": [dt_metrics.get("accuracy", 0.0), dt_metrics.get("precision", 0.0), dt_metrics.get("recall", 0.0)],
                            "Random Forest": [rf_metrics.get("accuracy", 0.0), rf_metrics.get("precision", 0.0), rf_metrics.get("recall", 0.0)]
                        }, index=["Accuracy", "Precision", "Recall"])
                        st.bar_chart(chart_data)
                    else:
                        st.error("Failed to train one or both models. Ensure there are enough records in the database.")
                except Exception as e:
                    st.error(f"Could not connect to endpoints: {e}")

    # ----------------- TAB: PREDICTOR -----------------
    with tab_predict:
        st.markdown("<div class='tab-header'>Eligibility Predictor Form</div>", unsafe_allow_html=True)
        
        st.write("Fill out the candidate's metrics below to evaluate their eligibility for aid program enrollment using the trained classifier.")
        
        with st.form("prediction_interactive_form"):
            c_age = st.number_input("Candidate Age", min_value=0, max_value=120, value=28)
            c_income = st.number_input("Candidate Annual Income ($)", min_value=0.0, value=35000.0)
            c_members = st.number_input("Number of Family Dependents", min_value=1, max_value=25, value=3)
            c_employment = st.selectbox("Candidate Employment Status", ["Employed", "Unemployed", "Retired", "Student"])
            c_education = st.selectbox("Candidate Education Level", ["High School", "Undergraduate", "Graduate", "Postgraduate"])
            c_disability = st.selectbox("Disability Status Indicator", ["No", "Yes"])
            
            c_model = st.selectbox("Inference Model Engine", ["decision_tree", "random_forest"])
            
            predict_submit = st.form_submit_button("🔮 Predict Eligibility Status")
            
            if predict_submit:
                payload = {
                    "age": c_age,
                    "family_income": c_income,
                    "family_members": c_members,
                    "employment_status": c_employment,
                    "education_level": c_education,
                    "disability_status": c_disability,
                    "model_type": c_model
                }
                try:
                    resp = requests.post(f"{API_URL}/predict/", json=payload, headers=get_auth_headers())
                    if resp.status_code == 200:
                        data = resp.json()
                        pred = data.get("prediction", "Unknown")
                        conf = data.get("confidence", 0.0)
                        
                        # Display output beautifully
                        st.write("---")
                        if pred == "Eligible":
                            st.markdown(
                                f"""
                                <div style="background-color: rgba(0, 230, 118, 0.1); border: 2px solid #00e676; border-radius: 12px; padding: 2rem; text-align: center;">
                                    <h2 style="color: #00e676; margin: 0;">🎉 CANDIDATE IS ELIGIBLE</h2>
                                    <p style="font-size: 1.2rem; margin: 0.5rem 0 0 0; color: white;">Confidence Probability: <b>{conf * 100:.1f}%</b></p>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
                        else:
                            st.markdown(
                                f"""
                                <div style="background-color: rgba(255, 82, 82, 0.1); border: 2px solid #ff5252; border-radius: 12px; padding: 2rem; text-align: center;">
                                    <h2 style="color: #ff5252; margin: 0;">❌ CANDIDATE NOT ELIGIBLE</h2>
                                    <p style="font-size: 1.2rem; margin: 0.5rem 0 0 0; color: white;">Confidence Probability: <b>{100 - (conf * 100):.1f}%</b></p>
                                </div>
                                """,
                                unsafe_allow_html=True
                            )
                    else:
                        st.error(f"Inference failed: {resp.status_code} - {resp.text}")
                except Exception as e:
                    st.error(f"Network error: {e}")
