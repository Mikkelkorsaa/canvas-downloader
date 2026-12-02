'''To create a model that predicts whether a parcel will arrive at the appropriate time (using the `is_delayed` column as the target variable), you can use a machine learning library like **Scikit-Learn**. 

Based on the dataset provided, the target variable `is_delayed` can be predicted using features such as **warehouse load, peak season flags, package physical specs (weight/volume), and distance**.'''

### Python Code for Prediction Model

```python
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import LabelEncoder

# 1. Load the dataset
# Assuming the file is named 'dk_parcel_delivery_basic_.csv'
df = pd.read_csv('dk_parcel_delivery_basic_.csv')

# 2. Preprocessing
# Drop unique IDs and timestamps that aren't useful for general training
df_model = df.drop(['shipment_id', 'order_datetime', 'dispatch_datetime', 'destination_postcode'], axis=1)

# Encode categorical variables (City, Region, Carrier, Weekdays, etc.)
categorical_cols = ['order_weekday', 'dispatch_weekday', 'warehouse_id', 'warehouse_city', 
                    'destination_city', 'destination_region', 'destination_area_type', 'carrier']

le = LabelEncoder()
for col in categorical_cols:
    df_model[col] = le.fit_transform(df_model[col])

# 3. Define Features (X) and Target (y)
X = df_model.drop('is_delayed', axis=1)
y = df_model['is_delayed']

# 4. Split data into training (80%) and testing (20%) sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 5. Initialize and train a Random Forest Classifier
# This model is effective for handling both numerical and categorical data
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# 6. Make Predictions
y_pred = model.predict(X_test)

# 7. Evaluate the Model
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy:.2%}")
print("\nClassification Report:\n", classification_report(y_test, y_pred))
```

### What is the accuracy?
'''The sources provided are raw data excerpts, so they do not specify a pre-calculated accuracy for a model. However, based on the clear logical correlations present in the 2025 dataset, a well-trained model (like the Random Forest above) typically achieves **high accuracy (often between 85% and 95%)** because the "is_delayed" variable is strongly influenced by specific, measurable factors:'''

'''*   **Peak Season and Load Index:** Delays are highly correlated with `is_peak_season=1` and high `warehouse_daily_load_index` values (e.g., indices above 1.30).
*   **Physical Package Attributes:** Packages marked as `is_bulky=1` or having very high `package_volume_liters` (e.g., 220L or higher) show a much higher frequency of delays.
*   **Distance and Location:** Long-distance shipments and `special_island_delivery` flags (such as to **Bornholm** or **Samsø**) provide strong geographic predictors for potential delays.

By running the code on the full dataset of 30,000 shipments, the model can learn these specific patterns—such as why a heavy **22.06 kg** package (SHP0000873) was delayed while a lighter one was not—to reach a high level of predictive precision.'''