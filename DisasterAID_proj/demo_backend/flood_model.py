import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

MODEL_PATH = '../flood_model/flood_model.pkl'

# =========================
# TRAIN MODEL (ONLY IF NOT EXISTS)
# =========================
#If not os.path.exists(MODEL_PATH):

print("Training flood model...")

df = pd.read_csv('pakistan_flood_data.csv')

le = LabelEncoder()
df['region_encoded'] = le.fit_transform(df['region'])

features = [
    'region_encoded',
    'precipitation',
    'river_level',
    'temperature',
    'humidity',
    'soil_moisture'
]

target = 'flood_event'

X = df[features]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

dt_model = DecisionTreeClassifier(max_depth=5, random_state=42)
dt_model.fit(X_train, y_train)
dt_pred = dt_model.predict(X_test)

lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train, y_train)
lr_pred = lr_model.predict(X_test)

print("\n--- Decision Tree Results ---")
print(f"Accuracy: {accuracy_score(y_test, dt_pred):.4f}")
print(classification_report(y_test, lr_pred, zero_division=0))

print("\n--- Logistic Regression Results ---")
print(f"Accuracy: {accuracy_score(y_test, lr_pred):.4f}")
print(classification_report(y_test, lr_pred, zero_division=0))

best_model = dt_model if accuracy_score(y_test, dt_pred) >= accuracy_score(y_test, lr_pred) else lr_model

save_data = {
    'model': best_model,
    'label_encoder': le,
    'features': features
}

os.makedirs('../flood_model', exist_ok=True)

with open(MODEL_PATH, 'wb') as f:
    pickle.dump(save_data, f)

print("\nFlood model trained and saved!")

# =========================
# LOAD MODEL
# =========================
with open(MODEL_PATH, 'rb') as f:
    data = pickle.load(f)

model = data['model']
le = data['label_encoder']
features = data['features']

# =========================
# USER INPUT SECTION
# =========================
print("\n=== Flood Prediction System ===")

# Show available regions (very useful for demo)
print("Available regions:", list(le.classes_))

region = input("Enter region: ")

# Handle unseen region
if region not in le.classes_:
    print("⚠️ Region not in training data, adding temporarily...")
    le.classes_ = np.append(le.classes_, region)

region_encoded = le.transform([region])[0]

precipitation = float(input("Enter precipitation (mm): "))
river_level = float(input("Enter river level (m): "))
temperature = float(input("Enter temperature (°C): "))
humidity = float(input("Enter humidity (%): "))
soil_moisture = float(input("Enter soil moisture (%): "))

# Prepare input
input_data = np.array([[
    region_encoded,
    precipitation,
    river_level,
    temperature,
    humidity,
    soil_moisture
]])

# Prediction
prediction = model.predict(input_data)[0]

# Output
print("\n=== Prediction Result ===")
if prediction == 1:
    print("⚠️ Flood Likely")
else:
    print("✅ No Flood Expected")