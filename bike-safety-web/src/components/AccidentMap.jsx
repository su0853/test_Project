// src/components/AccidentMap.jsx
import { useEffect, useState, useRef, useCallback } from "react";
import {
  GoogleMap,
  Marker,
  InfoWindow,
  MarkerClusterer,
  useJsApiLoader,
} from "@react-google-maps/api";
import { fetchNearbyAccidents } from "../services/accidentApi";

// 地圖容器尺寸
const containerStyle = {
  width: "100%",
  height: "500px",
};

// 初始中心點（關渡）
const INITIAL_CENTER = {
  lat: 25.127069,
  lng: 121.469259,
};

// 依照 zoom 粗略轉成查詢半徑（公尺）
function zoomToRadius(zoom) {
  if (zoom >= 20) return 150;
  if (zoom >= 18) return 300;
  if (zoom >= 16) return 500;
  if (zoom >= 14) return 1800;
  if (zoom >= 12) return 2400;
  if (zoom >= 10) return 4800;
  return 9600;
}

function AccidentMap() {
  const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY;

  // 載入 Google Maps JS API
  const { isLoaded } = useJsApiLoader({
    id: "google-map-script",
    googleMapsApiKey: apiKey,
  });

  // 直接存 Google Map 實體 & Circle 實體，不放在 state 裡
  const mapRef = useRef(null);
  const circleRef = useRef(null);

  // React state：中心點 / zoom / 查詢半徑 / 事故資料 / 被選中的事故
  const [center, setCenter] = useState(INITIAL_CENTER);
  const [zoom, setZoom] = useState(16);
  const [radius, setRadius] = useState(zoomToRadius(16));
  const [accidents, setAccidents] = useState([]);
  const [selectedAccident, setSelectedAccident] = useState(null);

  // 1. 從後端抓附近事故資料
  const loadAccidents = useCallback(async (lat, lng, r) => {
    try {
      const result = await fetchNearbyAccidents(lat, lng, r);
      // 只更新事故資料，不動 center / zoom / radius
      setAccidents(result.data);
    } catch (err) {
      console.error("載入事故資料失敗：", err);
    }
  }, []);

  // 2. 地圖載入完成時：取得 map 實體 & 建立唯一一個 Circle
  const handleLoad = useCallback((map) => {
    mapRef.current = map;

    // 只建立一次 Circle，之後都用 setCenter / setRadius 更新
    if (!circleRef.current && window.google) {
      circleRef.current = new window.google.maps.Circle({
        map,
        strokeColor: "#4285F4",
        strokeOpacity: 0.8,
        strokeWeight: 2,
        fillColor: "#4285F4",
        fillOpacity: 0.15,
      });
    }
  }, []);

  // 3. 地圖靜止(onIdle)時：更新中心 & zoom & 半徑
  const handleIdle = useCallback(() => {
    if (!mapRef.current) return;

    const gCenter = mapRef.current.getCenter();
    const gZoom = mapRef.current.getZoom();

    if (!gCenter || gZoom == null) return;

    const lat = gCenter.lat();
    const lng = gCenter.lng();
    const newZoom = gZoom;
    const newRadius = zoomToRadius(newZoom);

    setCenter({ lat, lng });
    setZoom(newZoom);
    setRadius(newRadius);
  }, []);

  // 4. center / radius 改變時：更新 Circle 位置與大小
  useEffect(() => {
    if (circleRef.current) {
      circleRef.current.setCenter(center);
      circleRef.current.setRadius(radius); // 單位：公尺
    }
  }, [center, radius]);

  // 5. center / radius 改變時：向後端重新抓事故資料
  useEffect(() => {
    loadAccidents(center.lat, center.lng, radius);
  }, [center.lat, center.lng, radius, loadAccidents]);

  // 6. 元件卸載時：把 Circle 從地圖移除（清理資源）
  useEffect(() => {
    return () => {
      if (circleRef.current) {
        circleRef.current.setMap(null);
        circleRef.current = null;
      }
    };
  }, []);

  if (!isLoaded) return <p>地圖載入中...</p>;

  return (
    <div>
      <p>
        目前中心：lat {center.lat.toFixed(5)}, lng {center.lng.toFixed(5)}
      </p>
      <p>目前 zoom：{zoom}</p>
      <p>查詢半徑：約 {radius} 公尺</p>
      <p>目前載入事故數量：{accidents.length}</p>

      <GoogleMap
        mapContainerStyle={containerStyle}
        center={center}
        zoom={zoom}
        onLoad={handleLoad}
        onIdle={handleIdle} // 拖曳、縮放結束時觸發
        options={{
          streetViewControl: false,
          fullscreenControl: false,
        }}
      >
        {/* 查詢中心（綠色小圓點） */}
        <Marker
          position={center}
          icon={{
            path: window.google.maps.SymbolPath.CIRCLE,
            scale: 6,
            fillColor: "green",
            fillOpacity: 1,
            strokeColor: "white",
            strokeWeight: 2,
          }}
        />

        {/* 從後端抓來的事故點，使用 MarkerClusterer */}
<MarkerClusterer>
  {(clusterer) =>
    accidents.map((item) => (
      <Marker
        key={item.id}
        position={{ lat: item.lat, lng: item.lon }}
        clusterer={clusterer}
        onClick={() => setSelectedAccident(item)}
      />
    ))
  }
</MarkerClusterer>

        {/* 被選中的事故 → 顯示 InfoWindow */}
        {selectedAccident && (
          <InfoWindow
            position={{
              lat: selectedAccident.lat,
              lng: selectedAccident.lon,
            }}
            onCloseClick={() => setSelectedAccident(null)}
          >
            <div style={{ fontSize: "14px" }}>
              <p>
                <strong>事故時間：</strong>
                {selectedAccident.accident_datetime}
              </p>
              <p>
                <strong>地點：</strong>
                {selectedAccident.location}
              </p>
              <p>
                <strong>風險分數：</strong>
                {selectedAccident.risk_score}
              </p>
              <p>
                <strong>死亡：</strong>
                {selectedAccident.death_count}，受傷：
                {selectedAccident.injury_count}
              </p>
            </div>
          </InfoWindow>
        )}
      </GoogleMap>
    </div>
  );
}

export default AccidentMap;
