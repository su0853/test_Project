import pandas as pd

# 讀取 107 年度 A1 交通事故資料
df = pd.read_csv("../raw/107_A1.csv", encoding="utf-8")

df = df.rename(columns={
    "發生時間": "datetime_raw",
    "發生地點": "location",
    "死亡受傷人數": "casualty",
    "車種": "vehicle",
    "經度": "lon",
    "緯度": "lat"
})
df["case_type"] = "A1"
import re  # 檔案最上面記得有這行

# 將「死亡1;受傷3」拆成 death_count=1, injury_count=3
def split_casualty(text):
    if pd.isna(text):
        return pd.Series([0, 0])
    text = str(text)

    # 找出「死亡後面的數字」與「受傷後面的數字」
    death_match = re.search(r"死亡(\d+)", text)
    injury_match = re.search(r"受傷(\d+)", text)

    death = int(death_match.group(1)) if death_match else 0
    injury = int(injury_match.group(1)) if injury_match else 0

    return pd.Series([death, injury])

# 套用到整個欄位，產生兩個新欄位
df[["death_count", "injury_count"]] = df["casualty"].apply(split_casualty)

import re

def convert_roc_datetime(text):
    """
    將「107年01月01日 05時12分00秒」→ 2018-01-01 05:12:00
    民國年 = 西元年 - 1911
    """
    if pd.isna(text):
        return pd.NaT

    # 用正則取出年月日時分秒
    m = re.match(r"(\d+)年(\d+)月(\d+)日\s+(\d+)時(\d+)分(\d+)秒", str(text))
    if not m:
        return pd.NaT

    roc_year = int(m.group(1))
    year = roc_year + 1911
    month = int(m.group(2))
    day = int(m.group(3))
    hour = int(m.group(4))
    minute = int(m.group(5))
    second = int(m.group(6))

    return pd.Timestamp(year, month, day, hour, minute, second)

df["datetime"] = df["datetime_raw"].apply(convert_roc_datetime)



# 把 NaN 先變成空字串，避免報錯
df["vehicle"] = df["vehicle"].fillna("")

# 用 ; 拆成陣列
df["vehicle_list"] = df["vehicle"].str.split(";")


def contains_bike(vlist):
    # vlist 可能是 list 或 NaN
    if not isinstance(vlist, list):
        return False

    keywords = ["自行車", "腳踏"]  # 之後如果有「電動自行車」也會被抓到

    for item in vlist:
        for k in keywords:
            if k in item:
                return True
    return False

df["is_bike"] = df["vehicle_list"].apply(contains_bike)

df_bike = df[df["is_bike"] == True].copy()

print("原始 A1 筆數：", len(df))
print("含自行車的 A1 筆數：", len(df_bike))
df_bike = df_bike.drop(columns=["datetime_raw", "casualty", "is_bike", "vehicle"])

##print(df_bike.head())
##print(df_bike[["datetime", "location", "case_type", "death_count", "injury_count"]].head())
df_bike.to_csv("../cleaned/107_A1_bike_cleaned.csv", index=False, encoding="utf-8")