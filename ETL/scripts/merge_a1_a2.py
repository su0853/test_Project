import pandas as pd

a1 = pd.read_csv("../cleaned/107_A1_bike_cleaned.csv", encoding="utf-8")
a2 = pd.read_csv("../cleaned/107_A2_bike_cleaned.csv", encoding="utf-8")

df_all = pd.concat([a1, a2], ignore_index=True)

print("A1 筆數：", len(a1))
print("A2 筆數：", len(a2))
print("合併後總筆數：", len(df_all))

df_all.to_csv("../cleaned/107_A1A2_bike_cleaned.csv", index=False, encoding="utf-8")
