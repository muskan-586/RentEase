from pathlib import Path
import pandas as pd
import joblib

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor

BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "rent_dataset.csv"
MODEL_PATH = BASE_DIR / "rent_model.pkl"

data = pd.read_csv(DATASET_PATH)

print("Dataset loaded successfully!")
print("Total records:", len(data))

X = data[
    [
        "city",
        "area",
        "property_type",
        "room_type",
        "amenities_count"
    ]
]

y = data["monthly_rent"]

categorical_features = [
    "city",
    "area",
    "property_type",
    "room_type"
]

numeric_features = ["amenities_count"]

preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        ),
        (
            "numeric",
            "passthrough",
            numeric_features
        )
    ]
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        (
            "regressor",
            RandomForestRegressor(
                n_estimators=100,
                random_state=42
            )
        )
    ]
)

model.fit(X, y)

joblib.dump(model, MODEL_PATH)

print("\nMachine Learning model trained successfully!")
print("Training records:", len(data))
print("Model saved at:", MODEL_PATH)

sample_property = pd.DataFrame([
    {
        "city": "Hyderabad",
        "area": "JNTU",
        "property_type": "PG",
        "room_type": "Sharing",
        "amenities_count": 5
    }
])

predicted_rent = model.predict(sample_property)[0]

print("\nSample Rent Prediction")
print("Predicted Monthly Rent: ₹", round(predicted_rent))

print("\nNote: This is a demonstration dataset.")
print("Use larger, real rental data for reliable predictions.")
