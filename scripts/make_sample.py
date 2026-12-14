import pandas as pd

df = pd.read_csv("D:/SEMESTER 5/DATA PROCESSING WORKFLOW/Final-Project/data/raw/credit_risk_dataset.csv")
df.sample(200, random_state=42).to_csv("D:/SEMESTER 5/DATA PROCESSING WORKFLOW/Final-Project/data/sample/credit_risk_sample_200.csv", index=False)
print("Sampel tersimpan.")