import pandas as pd

df = pd.read_csv("data/raw/credit_risk_dataset.csv")
print("Shape:", df.shape)
print("\nTipe data:\n", df.dtypes)
print("\nJumlah null per kolom:\n", df.isna().sum())
print("\nDuplikat persis:", df.duplicated().sum())
print("\nUmur > 100 tahun:", (df["person_age"] > 100).sum())
for col in ["person_home_ownership", "loan_intent", "loan_grade",
            "cb_person_default_on_file", "loan_status"]:
    print(f"\nNilai unik {col}:\n", df[col].value_counts(dropna=False))
print("\nStatistik numerik:\n", df.describe().T)
print("\nDefault rate:", round(df["loan_status"].mean(), 4))