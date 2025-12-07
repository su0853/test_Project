# 自行車道路風險分析與安全導航系統 — 學習紀錄（純文字整理版）

以下為重新整理、無 Emoji、純文字格式、排版乾淨的學習紀錄。

==================================================

## 1. 目前專題進度總覽

1. PostgreSQL + PostGIS 已完成安裝、啟動並可正常連線。
2. accidents 資料表已成功匯入 107、108、109 年度清洗後資料，共 60955 筆。
3. geom 欄位已加入並成功以 lon/lat 轉換為 Point(4326)。
4. 空間索引 (GIST) 已建立，可成功執行 ST_DWithin 查詢。
5. 後端（Node.js + Express）已完成：

   * /ping 健康檢查
   * /db-test 資料庫連線測試
   * /accidents/nearby API（可依照座標與半徑回傳事故資料）
6. 前端（React + Vite）已完成：

   * 基礎 React 環境啟動
   * Google Map 初始渲染
   * 多筆事故 Marker 動態載入
   * 地圖移動時自動重新查詢附近事故

==================================================

## 2. PostgreSQL 與 PostGIS 學習紀錄

### 2.1 建表

accidents 資料表欄位：

* id (BIGSERIAL)
* case_type
* accident_datetime
* location
* death_count
* injury_count
* lon
* lat
* hour
* time_period
* risk_score
* geom (geometry(Point,4326))

### 2.2 lon / lat 轉換為 geom

使用：
ST_SetSRID(ST_MakePoint(lon, lat), 4326)

### 2.3 空間索引

使用：
CREATE INDEX idx_accidents_geom ON accidents USING GIST (geom);

### 2.4 ST_DWithin 查詢

可成功查詢：某座標 200 公尺內的所有事故點。

==================================================

## 3. 後端 API 架構學習紀錄

### 3.1 server.js

負責：

* 啟動 Express
* 設定 CORS
* 分配路由 /accidents 給 accidentsRouter

### 3.2 routes/accidents.js

負責：

* 接住 /accidents 底下的所有子路徑
* 將 /nearby 轉給 controller

### 3.3 controllers/accidentsController.js

負責：

* 接收 /accidents/nearby 的 lat, lon, radius
* 構造 SQL（含 ST_DWithin）
* 回傳查詢結果

==================================================

## 4. React / Vite 前端學習紀錄

### 4.1 基礎架構

* main.jsx：將 App.jsx 注入 index.html 的 root
* App.jsx：整體畫面
* AccidentMap.jsx：地圖元件

### 4.2 使用的 Google Maps library

使用 @react-google-maps/api

* GoogleMap
* Marker
* useJsApiLoader

### 4.3 動態載入事故

前端透過 accidentApi.js 呼叫：
GET [http://localhost:3000/accidents/nearby](http://localhost:3000/accidents/nearby)
並將回傳的 lat/lon 放入 Marker

### 4.4 地圖移動後重新查詢

使用 onIdle 事件：當地圖停止移動後：

1. 取得中心座標
2. 根據 zoom 計算 radius
3. 呼叫後端 API 重新載入 Marker

==================================================

## 5. 目前地圖的運作流程（完整敘述）

1. React 載入 Google Map
2. 地圖顯示預設中心（淡水 / 關渡）
3. useEffect 第一次執行，向後端請求事故資料
4. 後端根據 center 與 radius 查詢 PostGIS
5. 回傳事故資料
6. React 將事故資料以多個 Marker 顯示
7. 若使用者移動地圖：

   * onIdle 觸發：取得新中心與 zoom
   * 計算新的 radius
   * 再次向後端查詢附近事故
   * 更新畫面上的 Marker

==================================================

## 6. 已完成功能清單

* 後端 API 可依據中心座標與半徑查詢事故
* PostGIS 可執行空間查詢
* React 可顯示 Google Map
* React 可顯示多筆事故 Marker
* 地圖移動時可即時重新查詢事故
* 將事故 Marker 點擊後顯示事故資訊（小視窗 InfoWindow）
==================================================

## 7. 下一步計畫（建議）

1. 
2. 加入搜尋框（如：輸入「中正區」自動移動到該區）
3. 加入風險熱區圖（Heatmap Layer）
4. 加入導航模式（顯示前方距離 200m 是否有事故）
5. 做出簡易 UI（側邊欄、查詢面板）
6. 日後可接 TGOS API 或 OpenStreetMap（非 Google 替代方案）

==================================================


