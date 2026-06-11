import pandas as pd
from sklearn.preprocessing import LabelEncoder

df = pd.read_csv("dataset/beneficiaries.csv")

encoder = LabelEncoder()

df["EmploymentStatus"] = encoder.fit_transform(df["EmploymentStatus"])
df["EducationLevel"] = encoder.fit_transform(df["EducationLevel"])
df["DisabilityStatus"] = encoder.fit_transform(df["DisabilityStatus"])
df["Eligibility"] = encoder.fit_transform(df["Eligibility"])

print(df.head())
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier

X = df[
[
"Age",
"Income",
"FamilyMembers",
"EmploymentStatus",
"EducationLevel",
"DisabilityStatus"
]
]

y = df["Eligibility"]

X_train,X_test,y_train,y_test = train_test_split(
X,y,test_size=0.2,random_state=42
)

model = RandomForestClassifier()

model.fit(X_train,y_train)

print("Model Trained Successfully")
from sklearn.metrics import accuracy_score

predictions = model.predict(X_test)

accuracy = accuracy_score(y_test,predictions)

print("Accuracy:",accuracy)
import joblib

joblib.dump(model,"model/model.pkl")