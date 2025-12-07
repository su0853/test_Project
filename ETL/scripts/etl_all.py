import pandas as pd
import re
from pathlib import Path

# ================================
# 設定
# ================================
OVERWRITE = True  # 若 cleaned 已有該年份檔案：True=覆蓋, False=跳過

# 假設專案結構類似：
# Project/
#   ├─ raw/
#   ├─ cleaned/
#   └─ scripts/etl_all.py （或 etl_all.py）
# 如果 etl_all.py 在 scripts/ 裡，就用 parent.parent
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw"
CLEANED_DIR = BASE_DIR / "cleaned"
CLEANED_DIR.mkdir(exist_ok=True)

# ================================
# 共用清洗函式
# ================================
def convert_roc_datetime(text: str):
    """將「107年01月01日 05時12分00秒」轉成 Timestamp（容錯版）"""
    if pd.isna(text):
        return pd.NaT
    text = str(text)
    m = re.match(r"(\d+)年(\d+)月(\d+)日\s+(\d+)時(\d+)分(\d+)秒", text)
    if not m:
        # 格式不符合，直接當作缺值
        return pd.NaT

    roc_year = int(m.group(1))
    year = roc_year + 1911
    month = int(m.group(2))
    day = int(m.group(3))
    hour = int(m.group(4))
    minute = int(m.group(5))

    # 秒數加上容錯，避免 60 秒或奇怪數值害整筆炸掉
    try:
        second = int(m.group(6))
    except ValueError:
        second = 0

    # clamp 到合法範圍 0–59
    if second < 0:
        second = 0
    elif second > 59:
        # 這裡你也可以選擇改成 59，或直接回傳 NaT
        # 先選擇 59，比較不會丟掉整筆資料
        second = 59

    try:
        return pd.Timestamp(year, month, day, hour, minute, second)
    except ValueError:
        # 萬一年月日本身有問題，就直接 NaT
        return pd.NaT


def split_casualty(text: str):
    """將「死亡1;受傷3」拆成 death_count, injury_count"""
    if pd.isna(text):
        return pd.Series([0, 0])
    text = str(text)
    death_match = re.search(r"死亡(\d+)", text)
    injury_match = re.search(r"受傷(\d+)", text)
    death = int(death_match.group(1)) if death_match else 0
    injury = int(injury_match.group(1)) if injury_match else 0
    return pd.Series([death, injury])


def contains_bike(vlist):
    """vehicle_list 裡是否包含自行車相關字樣"""
    if not isinstance(vlist, list):
        return False
    keywords = ["自行車", "腳踏"]  # 之後可再細調
    for item in vlist:
        for k in keywords:
            if k in item:
                return True
    return False


def hour_to_period(h: int):
    if pd.isna(h):
        return None
    if h < 6:
        return "深夜"
    elif h < 12:
        return "上午"
    elif h < 18:
        return "下午"
    else:
        return "晚間"


def risk_weight(row):
    # 先簡單版：有死亡=3，有受傷=2，其餘1
    if row["death_count"] > 0:
        return 3
    if row["injury_count"] > 0:
        return 2
    return 1


def clean_file(path: Path, case_type: str) -> pd.DataFrame:
    """
    清洗單一 A1/A2 原始檔，回傳「只包含自行車事故」的 DataFrame
    case_type: "A1" or "A2"
    """
    print(f"  讀取：{path.name} ({case_type})")
    df = pd.read_csv(path, encoding="utf-8")

    # 欄位重命名（依照內政部欄位命名，若未來有變動再調整）
    df = df.rename(columns={
        "發生時間": "datetime_raw",
        "發生地點": "location",
        "死亡受傷人數": "casualty",
        "車種": "vehicle",
        "經度": "lon",
        "緯度": "lat"
    })

    # 加上 A1 / A2 標記
    df["case_type"] = case_type

    # 時間轉換
    df["datetime"] = df["datetime_raw"].apply(convert_roc_datetime)

    # 死亡/受傷拆分
    df[["death_count", "injury_count"]] = df["casualty"].apply(split_casualty)

    # 車種拆分與自行車判斷
    df["vehicle"] = df["vehicle"].fillna("")
    df["vehicle_list"] = df["vehicle"].str.split(";")
    df["is_bike"] = df["vehicle_list"].apply(contains_bike)

    # 只保留有自行車參與的事故
    df_bike = df[df["is_bike"] == True].copy()

    # 時間衍生欄位
    df_bike["hour"] = df_bike["datetime"].dt.hour
    df_bike["time_period"] = df_bike["hour"].apply(hour_to_period)

    # 風險分數
    df_bike["risk_score"] = df_bike.apply(risk_weight, axis=1)

    # 移除中途用不到的欄位
    df_bike = df_bike.drop(
        columns=["datetime_raw", "casualty", "is_bike", "vehicle"],
        errors="ignore"
    )

    return df_bike


# ================================
# 主流程：掃 raw/，依年份處理 A1/A2（可含半年檔），合併後輸出
# ================================
def main():
    # 找出所有 raw/*.csv
    csv_files = list(RAW_DIR.glob("*.csv"))
    if not csv_files:
        print("⚠ raw/ 資料夾中沒有 .csv 檔案，程式結束。")
        return

    # year_case_map: { year: {"A1": [Path, ...], "A2": [Path, ...]} }
    year_case_map: dict[str, dict[str, list[Path]]] = {}

    # pattern：抓出「年份」與「A1/A2」，允許有無「類」，允許後面有括號描述（半年）
    pattern = re.compile(r"(\d+)年度(A[12])類?交通事故資料(?:\(.+\))?")

    for path in csv_files:
        m = pattern.search(path.stem)
        if not m:
            print(f"  ⚠ 無法從檔名解析年份/類別，跳過：{path.name}")
            continue
        year = m.group(1)   # 例如 "108"
        case = m.group(2)   # "A1" or "A2"

        year_case_map.setdefault(year, {}).setdefault(case, []).append(path)

    if not year_case_map:
        print("raw/ 資料夾中沒有匹配命名格式的檔案，程式結束。")
        return

    print("找到年份與類別：")
    for y, cases in sorted(year_case_map.items(), key=lambda x: int(x[0])):
        print(f"  年度 {y}: " + ", ".join(f"{k} x {len(v)} 檔" for k, v in cases.items()))

    # 逐年處理
    for year, case_dict in sorted(year_case_map.items(), key=lambda x: int(x[0])):
        out_path = CLEANED_DIR / f"{year}_A1A2_bike_cleaned.csv"

        # 若只想先處理 107 年以後，可以加這段
        if int(year) < 107:
            print(f"\n⏩ {year} 年度 (<107)，暫時跳過（之後做 geocoding 再處理）。")
            continue

        if out_path.exists() and not OVERWRITE:
            print(f"\n✅ {out_path.name} 已存在，且設定為不覆蓋，跳過。")
            continue

        print(f"\n=== 處理 {year} 年度 ===")
        dfs = []

        # 有 A1 就清洗該年度所有 A1 檔案
        if "A1" in case_dict:
            for p in case_dict["A1"]:
                df_a1 = clean_file(p, "A1")
                dfs.append(df_a1)
                print(f"  A1 檔案 {p.name} 自行車事故筆數：{len(df_a1)}")
        else:
            print("  ⚠ 此年度沒有 A1 檔案")

        # 有 A2 就清洗該年度所有 A2 檔案（可能半年 x2）
        if "A2" in case_dict:
            for p in case_dict["A2"]:
                df_a2 = clean_file(p, "A2")
                dfs.append(df_a2)
                print(f"  A2 檔案 {p.name} 自行車事故筆數：{len(df_a2)}")
        else:
            print("  ⚠ 此年度沒有 A2 檔案")

        if not dfs:
            print(f"  ⚠ {year} 年沒有任何可用資料，跳過輸出")
            continue

        df_all = pd.concat(dfs, ignore_index=True)
        print(f"  合併後筆數（A1+A2，自行車)：{len(df_all)}")

        # ✅ 指定要輸出的欄位（給 PostgreSQL 用）
        output_cols = [
            "case_type",      # A1 / A2
            "datetime",       # 事故時間（西元）
            "location",       # 地址
            "death_count",
            "injury_count",
            "lon",
            "lat",
            "hour",
            "time_period",
            "risk_score",
        ]

        # 若有欄位缺失，不會當掉，而是自動略過不存在的欄位
        existing_cols = [c for c in output_cols if c in df_all.columns]
        df_out = df_all[existing_cols]

        # 輸出（只輸出 df_out）
        df_out.to_csv(out_path, index=False, encoding="utf-8-sig")
        print(f"  ✅ 已輸出：{out_path.name}")

    print("\n全部年份處理完成。")


if __name__ == "__main__":
    main()
