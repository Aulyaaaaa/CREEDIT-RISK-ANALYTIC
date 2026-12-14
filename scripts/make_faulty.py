import pandas as pd

df = pd.read_csv("data/raw/credit_risk_dataset.csv")
n = int(len(df) * 0.15)
idx = df.sample(n, random_state=1).index
df.loc[idx, "loan_grade"] = "Z"          # kategori tidak valid
df.to_csv("data/raw/credit_risk_FAULTY.csv", index=False)
print(f"{n} baris dirusak dan disimpan ke credit_risk_FAULTY.csv")