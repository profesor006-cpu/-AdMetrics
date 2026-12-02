import pandas as pd

df = pd.read_csv("datos/KAG_conversion_data.csv")
print(df.shape)
print(df.columns.tolist())
print(df.isna().sum().sum())
print(((df["Clicks"] == 0) & (df["Total_Conversion"] > 0)).sum())
print(df.groupby("xyz_campaign_id")[["Spent", "Clicks", "Total_Conversion", "Approved_Conversion"]].sum())