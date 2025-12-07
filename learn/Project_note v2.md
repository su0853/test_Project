# 自行車道路風險分析與安全導航系統 — 專題學習紀錄

## 1. 專題概述

專題名稱：自行車道路風險分析與安全導航系統

主要目標：

* 利用政府開放資料（A1/A2 交通事故）
* 清洗資料、萃取自行車事故
* 在 PostGIS 中建立地理空間資料
* 提供後端 API
* 前端 Web 與 React Native 顯示地圖與風險提示

完整技術架構：

* ETL：Python, Pandas
* Database：PostgreSQL + PostGIS
* Backend：Node.js（Express 或 Fastify）
* Web 前端：React + Google Maps
* App 前端：React Native（Expo）
* Deployment：Vercel / Railway / Netlify

## 2. Stage 1 - 資料清洗 (ETL)

### 2.1 已學習內容

* Pandas 基本清洗流程
* 民國年轉換為西元年
* 車種欄位解析並判定是否包含自行車
* 死亡與受傷資訊拆分
* 風險分級邏輯（rule-based）
* 多年度批次處理與自動化

### 2.2 清洗後欄位

* case_type
* datetime
* location
* death_count
* injury_count
* lon
* lat
* hour
* time_period
* risk_score

### 2.3 目前成果

* A1/A2 清洗功能已可穩定執行
* 107、108（含上半年與下半年 A2）、109 年均可正確輸出 cleaned 檔案
* 清洗後輸出格式統一，便於資料庫匯入

### 2.4 待調整

* 在 etl_all.py 中固定 output_cols 欄位順序（已完成）
* 清洗後 CSV 可直接匯入 PostgreSQL accidents 資料表

### 2.5 TODO

* 驗證 cleaned CSV 欄位順序
* 開始匯入到 PostgreSQL

### 2.6 已知風險

* 若未固定欄位順序，匯入 PostgreSQL 可能造成欄位對應錯誤

### 2.7 決策

* 清洗輸出統一化，降低資料庫匯入成本

### 2.8 版本備註

* 106 年原始資料缺少 lon/lat
* 107 年起具備座標，可直接進行空間處理
* 106 年後續可加入地址轉經緯度（Geocoding）

### 2.9 關聯資料備忘

若未來需要分析事故 × 車種關係，可新增：

* vehicle_types 字典表
* accident_vehicles 關聯表

### 2.10 小結

目前優先處理 107 年以後具備座標的資料，完成 PostgreSQL 與 PostGIS 的整合。

### 2.11 清洗總結

107～109 年 cleaned CSV 已成功建立，欄位皆統一。

## 3. Stage 2 — PostgreSQL + PostGIS（完成）

已完成：

* PostgreSQL / PostGIS 安裝與啟用
* 建立 `accidents` 表
* 匯入 107–109 年 cleaned CSV（共 60955 筆）
* 新增 geom 欄位（geometry(Point, 4326)）
* 將 lon/lat 轉換為空間點（ST_MakePoint / ST_SetSRID）
* 建立 GIST 空間索引
* 完成 ST_DWithin（geography）距離查詢

## 4. Stage 3 — 後端 API（準備開始）

### ✔ Node.js 開發環境檢查

* Node.js 版本：v22.14.0（可用）
* npm 版本：11.2.0（可用）
* 已安裝 VS Code
* API 測試工具（Postman / Insomnia）— 尚未確認

### 📌 下一步工作

* 建立後端專案資料夾 `bike-safety-backend`
* 初始化專案：`npm init -y`
* 安裝必要套件：express、cors、nodemon
* 建立 `src/server.js`
* 寫下第一個 API：`/ping`
* 使用 `npm run dev` 啟動伺服器
* 使用瀏覽器測試 `http://localhost:3000/ping`

## 5. Stage 4 — React Web（未開始）

Stage 2 - PostgreSQL + PostGIS (進行中)

### 3.1 匯入資料完成（Checkpoint）

以下年度資料成功匯入 accidents 資料表：

* 107 年：18494 筆
* 108 年：20434 筆
* 109 年：22027 筆
  總計：60955 筆

### 3.2 使用的匯入指令（pgAdmin）

```
COPY accidents(case_type, accident_datetime, location, death_count, injury_count, lon, lat, hour, time_period, risk_score)
FROM 'D:/Desktop/Project/ETL/cleaned/107_A1A2_bike_cleaned.csv'
WITH (FORMAT csv, DELIMITER ',', HEADER, ENCODING 'UTF8');
```

注意：id 由 BIGSERIAL 自動產生，不從 CSV 匯入。

### 3.3 目前資料庫狀態

* spatial_ref_sys（PostGIS 系統表）
* accidents（已成功匯入 cleaned 資料）

### 3.4 下一步

1. 新增 geom 欄位：

```
ALTER TABLE accidents ADD COLUMN geom geometry(Point, 4326);
```

2. 將 lon/lat 轉為 Point：

```
UPDATE accidents SET geom = ST_SetSRID(ST_MakePoint(lon, lat), 4326) WHERE lon IS NOT NULL AND lat IS NOT NULL;
```

3. 建立 GIST 空間索引：

```
CREATE INDEX idx_accidents_geom ON accidents USING GIST (geom);
```

4. 測試附近查詢（ST_DWithin）

### 3.5 目前暫停點

已成功匯入資料，尚未開始空間欄位與索引建置。

### 3.6 為什麼要用 GIS？

* 能查詢指定座標附近事故
* 能查詢地圖視窗範圍內事故
* 可在導航過程中判定前方風險
* PostGIS 提供高效空間索引，查詢速度比一般資料庫快很多

## 4. Stage 3 - 後端 API (未開始)

（內容待補）

## 5. Stage 4 - React Web (未開始)

（內容待補）

## 6. Stage 5 - React Native (未開始)

（內容待補）

## 7. Stage 6 - 部署 (未開始)

（內容待補）

## 8. 心得與反思 (最後撰寫)

（內容待補）
