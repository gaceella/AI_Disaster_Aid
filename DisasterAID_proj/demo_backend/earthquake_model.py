import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

MODEL_PATH = '../earthquake_model/earthquake_model.pkl'

# =========================
# TRAIN MODEL (ONLY IF NOT EXISTS)
# =========================
# if not os.path.exists(MODEL_PATH):

print("Training earthquake model...")

df = pd.read_csv('earthquake_data.csv')

# Encode region names
le = LabelEncoder()
df['region_encoded'] = le.fit_transform(df['region'])

# Features and target
features = [
    'region_encoded',
    'magnitude',
    'depth_km',
    'latitude',
    'longitude',
    'fault_proximity_km',
    'previous_quakes_30d'
]

target = 'dangerous'

X = df[features]
y = df[target]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# =========================
# DECISION TREE MODEL
# =========================
dt_model = DecisionTreeClassifier(
    max_depth=6,
    random_state=42
)

dt_model.fit(X_train, y_train)
dt_pred = dt_model.predict(X_test)

# =========================
# LOGISTIC REGRESSION MODEL
# =========================
lr_model = LogisticRegression(
    max_iter=1000,
    random_state=42,
    class_weight='balanced'
)

lr_model.fit(X_train, y_train)
lr_pred = lr_model.predict(X_test)

# =========================
# RESULTS
# =========================
print("\n--- Decision Tree Results ---")
print(f"Accuracy: {accuracy_score(y_test, dt_pred):.4f}")
print(classification_report(y_test, dt_pred, zero_division=0))

print("\n--- Logistic Regression Results ---")
print(f"Accuracy: {accuracy_score(y_test, lr_pred):.4f}")
print(classification_report(y_test, lr_pred, zero_division=0))

# =========================
# CHECK CLASS DISTRIBUTION
# =========================
print("\nClass Distribution:")
print(df['dangerous'].value_counts())

# =========================
# SELECT BEST MODEL
# =========================
best_model = (
    dt_model
    if accuracy_score(y_test, dt_pred) >= accuracy_score(y_test, lr_pred)
    else lr_model
)

# Save model
save_data = {
    'model': best_model,
    'label_encoder': le,
    'features': features
}

os.makedirs('../earthquake_model', exist_ok=True)

with open(MODEL_PATH, 'wb') as f:
    pickle.dump(save_data, f)

print("\nEarthquake model trained and saved!")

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
print("\n=== Earthquake Danger Prediction System ===")

# Show available regions
print("Available regions:", list(le.classes_))

region = input("Enter region name: ")

# Handle unseen region safely
if region not in le.classes_:
    print("⚠️ Region not in training data, adding temporarily...")
    le.classes_ = np.append(le.classes_, region)

region_encoded = le.transform([region])[0]

# User inputs
magnitude = float(input("Enter magnitude: "))
depth = float(input("Enter depth (km): "))
latitude = float(input("Enter latitude: "))
longitude = float(input("Enter longitude: "))
fault_distance = float(input("Enter fault proximity (km): "))
prev_quakes = int(input("Enter number of quakes in last 30 days: "))

# Prepare input data
input_data = np.array([[
    region_encoded,
    magnitude,
    depth,
    latitude,
    longitude,
    fault_distance,
    prev_quakes
]])

# Prediction
prediction = model.predict(input_data)[0]

# =========================
# OUTPUT
# =========================
print("\n=== Prediction Result ===")

if prediction == 1:
    print("⚠️ Dangerous Earthquake Likely")
else:
    print("✅ Not Dangerous")