import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

df = pd.read_csv("health_data.csv")

X = df[['Glucose', 'Haemoglobin', 'Cholesterol']]
y = df['Condition']

model = RandomForestClassifier()

model.fit(X, y)

pickle.dump(model, open("model.pkl", "wb"))

print("Model Trained Successfully")