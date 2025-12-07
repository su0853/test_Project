# 🚴‍♂️ 自行車道路風險分析與安全導航系統 — 專題學習紀錄

## 📌 1. 專題概述

**專題名稱：** 自行車道路風險分析與安全導航系統
**主要目標：**

* 利用政府開放資料（A1/A2 交通事故）
* 清洗資料、萃取自行車事故資訊
* 在 PostGIS 中建立地理空間資料
* 提供後端 API
* 前端 Web + React Native 顯示地圖與風險提示

**完整技術架構：**

* **ETL：** Python, Pandas, GeoPandas
* **Database：** PostgreSQL + PostGIS
* **Backend：** Node.js（Express / Fastify）
* **Web 前端：** React + Google Maps
* **App 前端：** React Native（Expo）
* **Deployment：** Vercel / Railway / Netlify

## 📘 2. Stage 1 — 資料清洗（ETL）

### 2.1 我學到的內容

* Pandas 基本清洗與欄位處理
* 民國年 → 西元年轉換
* 車種欄位解析（分號分隔）
* 自行車相關事故濾出（關鍵字比對）
* 死傷狀態拆分
* 風險分級（自訂簡單 rule-based）
* 多年度批次處理（ETL 自動化）

### 2.2 清洗後欄位

| 欄位名稱         | 說明                   |
| ------------ | -------------------- |
| case_type    | A1 / A2              |
| datetime     | 事故發生時間（西元 Timestamp） |
| location     | 事故地點文字               |
| death_count  | 死亡人數                 |
| injury_count | 受傷人數                 |
| lon / lat    | 經緯度（WGS84）           |
| hour         | 時間（0–23）             |
| time_period  | 上午 / 下午 / 晚間 / 深夜    |
| risk_score   | 風險分數                 |

### 2.3 目前成果

✔ A1/A2 清洗功能正常
✔ 各年度能自動輸出 `{year}_A1A2_bike_cleaned.csv`
✔ 每個 cleaned CSV 格式一致、可匯入 DB（接下來會在 ETL 中加入固定輸出欄位順序，讓匯入 PostgreSQL 更簡單）

### 2.4 下一步（ETL 調整計畫）

* 在 `etl_all.py` 中，於輸出前加入 `output_cols` 設定，只輸出：

  * `case_type`
  * `datetime`
  * `location`
  * `death_count`
  * `injury_count`
  * `lon`
  * `lat`
  * `hour`
  * `time_period`
  * `risk_score`
* 重新執行 ETL，產生欄位順序穩定的 `{year}_A1A2_bike_cleaned.csv`。
* 使用這個版本的 CSV 匯入 PostgreSQL 的 `accidents` 資料表。

### 2.5 TODO

* [ ] 修改 ETL 輸出欄位順序
* [ ] 驗證 cleaned CSV 欄位名稱與順序
* [ ] 開始匯入到 PostgreSQL `accidents` 表

### 2.6 已知風險

* 若不先固定輸出欄位，未來 PostgreSQL 匯入時會因欄位過多或順序不穩定而增加錯誤處理成本。

### 2.7 決策

* 決定先優化 ETL 輸出欄位，確保資料庫匯入流程簡潔、穩定。

### 2.8 版本備註

* 106 年度原始資料欄位中尚未提供 `經度`、`緯度` 欄位，107 年度起才有 lon/lat，可從清洗後檔案中驗證。
* 目前 ETL 已確認 107 年（含之後年度）的 cleaned 檔案欄位順序為：`case_type, datetime, location, death_count, injury_count, lon, lat, hour, time_period, risk_score`。
* 對於缺少 lon/lat 的早期年度（例如 106 年），暫定策略：

  * 先完成 107 年以後資料的匯入與空間分析流程。
  * 之後再加入「地址 → 經緯度」的地理編碼（Geocoding）步驟，補齊 106 年的座標，並更新資料庫。

### 2.9 後續關聯設計（備忘）

* `vehicle_list` 在 ETL 中目前僅用來判斷是否為自行車事故，不匯入 `accidents`。
* 若未來需要分析「事故 × 車種」關係，將新增：

  * `vehicle_types` 字典表
  * `accident_vehicles` 關聯表

### 2.10 小結

* 目前重點是先讓 107 年以後有 lon/lat 的資料完成 PostgreSQL / PostGIS 流程（匯入、geom 建立、GIST 索引、ST_DWithin 查詢）。
* 早期缺少座標的年度則以「地理編碼」為後續擴充工作，避免一開始就被卡在地址轉座標問題。

### 2.11 目前成果

✔ A1/A2 清洗功能正常
✔ 各年度能自動輸出 `{year}_A1A2_bike_cleaned.csv`
✔ 每個 cleaned CSV 格式一致、可匯入 DB

## 🌍 3. Stage 2 — PostgreSQL + PostGIS（進行中）

### 📌 3.X 匯入資料完成（Checkpoint）

截至目前，已成功將三個年度的 cleaned CSV 資料匯入 `accidents` 表：

* **107 年**：18494 筆
* **108 年**：20434 筆
* **109 年**：22027 筆

累計筆數：**60955 筆**（與 ETL 輸出吻合）

### ✔ 使用的指令（pgAdmin Query Tool）

在 pgAdmin 中需使用 **COPY（SQL 指令）** 而不是 CLI 的 `\copy`：

```sql
COPY accidents(case_type, accident_datetime, location, death_count, injury_count, lon, lat, hour, time_period, risk_score)
FROM 'D:/Desktop/Project/ETL/cleaned/107_A1A2_bike_cleaned.csv'
WITH (FORMAT csv, DELIMITER ',', HEADER, ENCODING 'UTF8');
```

`id` 欄位自動由 `BIGSERIAL` 產生，因此 **不匯入 CSV 中第一欄**。

### ✔ 資料庫目前狀態

目前 `bike_safety` → `public` schema 有兩張表：

* `spatial_ref_sys`（PostGIS 系統表，自動產生）
* `accidents`（使用者資料表，已成功匯入三年度資料）

### 🎯 下一步（尚未執行）

接下來要完成 PostGIS 空間欄位與索引建置：

1. 新增 geom 欄位：

   ```sql
   ALTER TABLE accidents
   ADD COLUMN geom geometry(Point, 4326);
   ```
2. 使用 lon/lat 填入 geom：

   ```sql
   UPDATE accidents
   SET geom = ST_SetSRID(ST_MakePoint(lon, lat), 4326)
   WHERE lon IS NOT NULL AND lat IS NOT NULL;
   ```
3. 建立 GIST 空間索引：

   ```sql
   CREATE INDEX idx_accidents_geom
   ON accidents USING GIST (geom);
   ```
4. 執行第一次 ST_DWithin 測試（附近事故查詢）。

### 🛑 當前暫停點

目前暫停於：

> **「已成功匯入 107–109 年事故資料（共 60955 筆）」**

尚未開始 建立 geom / 建立 GIST / 空間查詢。

### 3.1 我為什麼要用 GIS？

* 需要「查詢某座標附近事故」（距離查詢）
* 需要地圖視窗內的事故點（矩形空間查詢）
* 需要在導航中做「前方 100 公尺事故警示」
* PostGIS 提供：

  * ST_Point
  * ST_DWithin
  * ST_MakeEnvelope
  * 空間索引（GIST）
    → **這些功能是一般資料庫做不到或速度太慢**

### 3.2 安裝與確認成果

✔ PostgreSQL 16
✔ PostGIS 3.6（成功啟用）
✔ `SELECT postgis_full_version();` 顯示正常

### 3.3 accidents 資料表

```sql
CREATE TABLE accidents (
    id                BIGSERIAL PRIMARY KEY,
    case_type         VARCHAR(2),
    accident_datetime TIMESTAMP,
    location          TEXT,
    death_count       INTEGER,
    injury_count      INTEGER,
    lon               DOUBLE PRECISION,
    lat               DOUBLE PRECISION,
    hour              SMALLINT,
    time_period       VARCHAR(10),
    risk_score        INTEGER
);
```

### 3.4 目前進度

* 已安裝 PostgreSQL 16 並確認安裝路徑在 `D:/PostgreSQL/16`。
* 已建立資料庫：`bike_safety`。
* 已在 `bike_safety` 中啟用 PostGIS，`SELECT postgis_full_version();` 執行成功。
* 已確認 `postgres` 使用者密碼目前為：`0000`（實際密碼僅記錄於本機與 .env，不會寫入程式碼版本庫）。
* 已了解 `pg_hba.conf` 影響本機連線是否需要密碼，並完成：

  * 暫時改為 `trust` 以便重設密碼。
  * 重設完成後改回 `scram-sha-256`，維持安全設定。

### 3.5 下一步待完成

* 建立 `accidents` 資料表（結構如上 3.3）。
* 確認 ETL 匯出的 `{year}_A1A2_bike_cleaned.csv` 欄位順序與資料型態。
* 使用 `psql` 或 `pgAdmin` 將 cleaned CSV 匯入 `accidents`。
* 新增 `geom geometry(Point, 4326)` 欄位。
* 使用 `ST_SetSRID(ST_MakePoint(lon, lat), 4326)` 將座標轉為空間欄位。
* 建立 GIST 空間索引，優化附近查詢。
* 寫第一個測試查詢：`ST_DWithin` 查「某座標 200 公尺內的事故」。

## 🔧 4. Stage 3 — 後端 API（未開始）. Stage 3 — 後端 API（未開始）

（內容待補）

## 🗺 5. Stage 4 — React Web（未開始）

（內容待補）

## 📱 6. Stage 5 — React Native（未開始）

（內容待補）

## 🚀 7. Stage 6 — 部署（未開始）

（內容待補）

## 💡 8. 心得與反思（最後撰寫） Stage 1 — 資料清洗（ETL）

（內容待補）

## 🌍 3. Stage 2 — PostgreSQL + PostGIS（進行中）

（內容待補）

## 🔧 4. Stage 3 — 後端 API（未開始）

（內容待補）

## 🗺 5. Stage 4 — React Web（未開始）

（內容待補）

## 📱 6. Stage 5 — React Native（未開始）

（內容待補）

## 🚀 7. Stage 6 — 部署（未開始）

（內容待補）

## 💡 8. 心得與反思（最後撰寫）
