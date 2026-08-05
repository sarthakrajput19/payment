import pandas as pd
from sklearn.preprocessing import LabelEncoder

# Sample dataset
data = {
    "Name": ["A", "B", "C", "D"],
    "Age": [21, 22, None, 24],
    "City": ["Delhi", "Panipat", "Delhi", "Karnal"]
}

df = pd.DataFrame(data)

print("Original Data:")
print(df)

# Fill missing values
df["Age"] = df["Age"].fillna(df["Age"].mean())

# Encode categorical column
encoder = LabelEncoder()
df["City"] = encoder.fit_transform(df["City"])

print("\nAfter Preprocessing:")
print(df)
