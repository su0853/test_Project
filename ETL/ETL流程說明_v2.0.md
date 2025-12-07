# ETL流程說明_v2.0.md
自行車道路風險分析與安全導航系統  
ETL (Extract Transform Load) 作業流程說明文件

## 1. 檔案目的
本文件說明本專題中 A1/A2 交通事故資料的 ETL 流程，包括：

- 原始資料來源與資料夾結構  
- A1/A2 清洗邏輯  
- 多年度合併策略  
- Python 腳本編排方式  
- 清洗後輸出格式  
- 匯入資料庫前的欄位規格  

本文件屬於正式規格，用於 GitHub 專題文件、報告附錄或後續擴充使用。

## 2. 專案資料夾結構
```python
ETL/
 ├─ raw/                         指政府開放資料原始 CSV
 │    ├─ 107年度A1交通事故資料.csv
 │    ├─ 107年度A2交通事故資料.csv
 │    ├─ 108年度A2交通事故資料(108年1月-6月).csv
 │    ├─ 108年度A2交通事故資料(108年7月-12月).csv
 │    ...
 │
 ├─ cleaned/                     清洗後輸出 (只包含自行車事故)
 │    ├─ 107_A1A2_bike_cleaned.csv
 │    ├─ 108_A1A2_bike_cleaned.csv
 │    └─ 109_A1A2_bike_cleaned.csv
 │
 └─ scripts/                     ETL Python 腳本
      ├─ etl_a1.py               (舊版本：處理單獨 A1)
      ├─ etl_a2.py               (舊版本：處理單獨 A2)
      ├─ merge_a1_a2.py          (舊版本：合併 A1/A2)
      └─ etl_all.py              主流程，多年度自動 ETL
```

## 3. 原始資料格式說明 (raw)

### 3.1 檔名格式
原始資料檔名格式如下：

x年度A1交通事故資料.csv  
x年度A2交通事故資料.csv  

有些年度具有半年分段，如：

108年度A2交通事故資料(108年1月-6月).csv  
108年度A2交通事故資料(108年7月-12月).csv  

ETL 中已用正規表達式自動解析。

### 3.2 主要欄位

發生時間：如 107年01月01日 05時12分00秒  
發生地點：地址文字  
死亡受傷人數：死亡1;受傷0  
車種：分號分隔  
經度 lon：WGS84  
緯度 lat：WGS84  

## 4. 清洗邏輯 (A1/A2 共用流程)

Step 1 讀取 CSV  
Step 2 欄位英文化  
Step 3 設定 case_type  
Step 4 民國年轉西元  
Step 5 死傷拆分  
Step 6 車種拆分  
Step 7 判斷是否為自行車事故  
Step 8 只保留自行車事故  
Step 9 衍生欄位 (hour, time_period)  
Step 10 風險分數  
Step 11 移除不需要欄位  

## 5. 清洗後輸出欄位順序

case_type  
datetime  
location  
death_count  
injury_count  
lon  
lat  
hour  
time_period  
risk_score  

## 6. 多年度自動 ETL 流程 (etl_all.py)

功能：

1. 掃描 raw/ 中所有 CSV  
2. 解析年度與 A1/A2  
3. 支援半年分段自動合併  
4. 執行清洗  
5. 輸出年度合併檔案  

執行方式：

python etl_all.py

輸出：

107_A1A2_bike_cleaned.csv  
108_A1A2_bike_cleaned.csv  
109_A1A2_bike_cleaned.csv  

## 7. 資料品質注意事項

106 年缺少 lon/lat  
108 年以後 A2 可能分兩檔  
時間有少數秒數異常  

## 8. 匯入資料庫前確認

- 欄位順序一致  
- UTF 8  
- lon/lat 為 float  
- datetime 可解析  

## 9. 後續擴充

- 早期年度補座標  
- 車種正規化  
- 自動新增年度資料  

## 10. 結語

此 ETL 流程已完成：

- 多年度自動化  
- 格式一致化  
- 可直接載入 PostgreSQL 和 PostGIS  
- 自行車事故自動過濾  

