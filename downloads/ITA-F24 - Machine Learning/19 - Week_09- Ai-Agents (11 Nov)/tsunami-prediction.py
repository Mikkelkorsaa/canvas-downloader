# Tsunami prediction - Make your own version using a neural network, or logistic regression.
# Eaaa. December 2025.

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt

# 1. INDLÆS DATA (Kaggle dataset: global-earthquake-tsunami-risk-assessment-dataset)
# Erstat 'earthquake_data_tsunami.csv' med stien til din downloadede fil.
df = pd.read_csv("earthquake_data_tsunami.csv")

# 2. DATA PRÆPARATION
# Vi vælger numeriske features og målvariablen 'tsunami' (0=Ingen, 1=Tsunami)
features = ['magnitude', 'depth', 'cdi', 'mmi', 'sig', 'nst', 'dmin', 'gap', 'latitude', 'longitude']
X = df[features]
y = df['tsunami']

# Opdel i trænings- og testdata (80/20)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

# 3. TRÆNING OG EVALUERING
# Random Forest med 'balanced' klassevægtning
model = RandomForestClassifier(n_estimators=100, class_weight='balanced', random_state=42)
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

# Resultater
print(classification_report(y_test, y_pred))
