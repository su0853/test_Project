#  ETL 流程說明

本文說明目前專題中，針對 **交通事故 A1 / A2 資料** 的 ETL（Extract–Transform–Load）流程與腳本架構：

- 原始資料放哪裡、長怎樣  
- 各支 Python 腳本的功能  
- 清洗後輸出檔案的命名規則  
- 之後整合多年度資料的方式  

---

以下為重新排版後的 Markdown 版本，內容結構更清楚、語意一致、方便後續放進 GitHub、Notion 或正式文件。

---

## 1. 專案資料夾結構

```text
ETL/
 ├─ raw/              # 原始政府開放資料 CSV（A1/A2）
 │    ├─ 106年度A1交通事故資料.csv
 │    ├─ 106年度A2交通事故資料.csv
 │    ├─ 107年度A1交通事故資料.csv
 │    └─ 107年度A2交通事故資料.csv
 │    ...（可加入更多年度）
 │
 ├─ cleaned/          # 清洗後輸出（僅自行車事故）
 │    ├─ 106_A1A2_bike_cleaned.csv
 │    └─ 107_A1A2_bike_cleaned.csv
 │
 └─ scripts/          # Python 腳本
      ├─ etl_a1.py
      ├─ etl_a2.py
      ├─ merge_a1_a2.py
      └─ etl_all.py   # 多年度自動化整合
```

---

## 2. 原始資料格式說明（raw/）

### 2.1 檔名命名規則

原始檔案命名依政府開放資料格式：

```
x年度A1交通事故資料.csv
x年度A2交通事故資料.csv
```

例如：

```
107年度A1交通事故資料.csv
107年度A2交通事故資料.csv
```

### 2.2 原始欄位（A1/A2 共通）

* **發生時間**（如：107年01月01日 05時12分00秒）
* **發生地點**（文字地址）
* **死亡受傷人數**（如：死亡1;受傷0）
* **車種**（多筆以分號 ; 分隔）
* **經度／緯度**（WGS84）

### 2.3 A1 / A2 的差異

* **A1**：死亡事故（當場或 24 小時內死亡）
* **A2**：受傷事故（未死亡／延遲死亡）

ETL 中會以欄位 `case_type = "A1" / "A2"` 區分。

---

## 3. etl_a1.py：處理 A1 死亡事故

### 3.1 輸入

```
../raw/x年度A1交通事故資料.csv
```

### 3.2 處理邏輯

以下為 A1 清洗流程（逐步）：

####  Step 1 — 讀取 CSV

使用 `pd.read_csv()` 讀入資料。

####  Step 2 — 欄位英文化

| 原始欄位   | 新欄位          |
| ------ | ------------ |
| 發生時間   | datetime_raw |
| 發生地點   | location     |
| 死亡受傷人數 | casualty     |
| 車種     | vehicle      |
| 經度     | lon          |
| 緯度     | lat          |

####  Step 3 — 加入類型標記

```
df["case_type"] = "A1"
```

####  Step 4 — 時間轉換（民國 → 西元）

將 `107年01月01日 05時12分00秒` 解析成：

```
2018-01-01 05:12:00
```

並儲存為 `datetime` 欄位。

####  Step 5 — 拆分死亡／受傷

```
死亡1;受傷3  →  death_count = 1, injury_count = 3
```

####  Step 6 — 車種拆分（陣列格式）

```
自用-小客車;腳踏自行車-慢車
→ ["自用-小客車", "腳踏自行車-慢車"]
```

####  Step 7 — 判斷自行車事故

若車種包含「自行車」或「腳踏」→ 標記 `is_bike = True`

####  Step 8 — 僅保留自行車事故

```
df_bike = df[df["is_bike"] == True]
```

####  Step 9 — 時間衍生欄位

* **hour**（0–23）
* **time_period**（深夜 / 上午 / 下午 / 晚間）

####  Step 10 — 風險分數計算（暫定）

* 有死亡 → 3
* 無死亡但有受傷 → 2
* 其他 → 1

####  Step 11 — 移除過程欄位

刪除：

* datetime_raw
* casualty
* vehicle
* is_bike

### 3.3 輸出

```
../cleaned/x_A1_bike_cleaned.csv
```

---

## 4. etl_a2.py：處理 A2 受傷事故

功能、流程與 A1 幾乎相同，差別只有：

```
df["case_type"] = "A2"
```

輸出：

```
../cleaned/x_A2_bike_cleaned.csv
```

---

## 5. merge_a1_a2.py：合併單年度 A1 + A2

### 5.1 輸入

```
../cleaned/x_A1_bike_cleaned.csv
../cleaned/x_A2_bike_cleaned.csv
```

### 5.2 合併流程

1. 分別讀取 A1、A2 清洗資料
2. 使用 `pd.concat()` 合併
3. 確保欄位一致
4. 輸出年度合併檔

### 5.3 輸出

```
../cleaned/x_A1A2_bike_cleaned.csv
```

---

## 6. etl_all.py：多年度自動化 ETL

此腳本能自動：

1. 掃描 raw/ 所有 `.csv`
2. 從檔名判斷「年度」與「A1/A2」
3. 執行該年度的 A1/A2 清洗
4. 自動合併
5. 自動輸出到 cleaned/

### 6.1 技術重點

* 使用 `pathlib.Path.glob()` 掃描
* 使用正規表示式解析年度與類別
* 動態建立 year → {A1, A2} map
* 控制輸出是否覆蓋（OVERWRITE 參數）

### 6.2 執行方式

```
python etl_all.py
```

程式將逐年度輸出：

```
x_A1A2_bike_cleaned.csv
```

---

---

## 7. 清洗後資料用途

清洗後資料（x_A1A2_bike_cleaned.csv）將用於：

### 🔹 1. GeoPandas → 轉成 POINT（GIS）

### 🔹 2. 匯入 PostgreSQL + PostGIS

### 🔹 3. 後端 API（自行車事故查詢 / 風險評估）

### 🔹 4. 前端 Web / App 地圖呈現

---


