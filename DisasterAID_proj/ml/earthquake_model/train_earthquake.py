import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
import pickle
import os

df = pd.read_csv('../datasets/earthquake_data.csv')

le = LabelEncoder()
df['region_encoded'] = le.fit_transform(df['region'])

features = ['region_encoded', 'magnitude', 'depth_km', 'latitude', 'longitude', 'fault_proximity_km', 'previous_quakes_30d']
target = 'dangerous'

X = df[features]
y = df[target]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

dt_model = DecisionTreeClassifier(max_depth=6, random_state=42)
dt_model.fit(X_train, y_train)
dt_pred = dt_model.predict(X_test)

lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train, y_train)
lr_pred = lr_model.predict(X_test)

print("--- Decision Tree Results ---")
print(f"Accuracy: {accuracy_score(y_test, dt_pred):.4f}")
print(classification_report(y_test, dt_pred))

print("--- Logistic Regression Results ---")
print(f"Accuracy: {accuracy_score(y_test, lr_pred):.4f}")
print(classification_report(y_test, lr_pred))

best_model = dt_model if accuracy_score(y_test, dt_pred) >= accuracy_score(y_test, lr_pred) else lr_model

save_data = {
    'model': best_model,
    'label_encoder': le,
    'features': features
}

os.makedirs('../earthquake_model', exist_ok=True)
with open('../earthquake_model/earthquake_model.pkl', 'wb') as f:
    pickle.dump(save_data, f)

print("\nEarthquake model saved to earthquake_model/earthquake_model.pkl")