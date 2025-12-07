import re
from pathlib import Path

# === 路徑設定 ===
# 假設這支檔案和 raw/ 資料夾在同一層：
# 專案/
#   ├─ raw/
#   ├─ etl_all.py
#   └─ test_filename_pattern.py
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw"

# === 想要測試的正則 ===
# 1. 抓出「年份」和「A1/A2」
# 2. 允許「類」這個字可有可無
# 3. 允許後面出現括號文字，例如：(107年1月-6月)
pattern = re.compile(r"(\d+)年度(A[12])類?交通事故資料(?:\(.+\))?")

def main():
    print(f"RAW_DIR = {RAW_DIR}")
    if not RAW_DIR.exists():
        print("⚠ 找不到 raw/ 資料夾，請確認路徑。")
        return

    csv_files = sorted(RAW_DIR.glob("*.csv"))
    if not csv_files:
        print("⚠ raw/ 底下沒有 .csv 檔案。")
        return

    print("=== 開始檢查檔名是否符合 pattern ===")
    unmatched = []

    for path in csv_files:
        stem = path.stem  # 檔名不含副檔名
        m = pattern.search(stem)
        if m:
            year = m.group(1)
            case = m.group(2)  # "A1" or "A2"
            print(f"✅ {path.name:35s}  -> year={year}, case={case}")
        else:
            print(f"❌ {path.name:35s}  -> 不符合 pattern")
            unmatched.append(path.name)

    print("\n=== 檢查結束 ===")
    if unmatched:
        print("以下檔名沒有被 match 到，需要調整 pattern 或檔名：")
        for name in unmatched:
            print("  -", name)
    else:
        print("🎉 所有 .csv 檔名都成功 match！")

if __name__ == "__main__":
    main()
