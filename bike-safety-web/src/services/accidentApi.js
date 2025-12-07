const BASE_URL = "http://localhost:3000"; // 你的 Node.js 後端網址

export async function fetchNearbyAccidents(lat, lon, radius) {
  const url = `${BASE_URL}/accidents/nearby?lat=${lat}&lon=${lon}&radius=${radius}`;

  const res = await fetch(url);
  if (!res.ok) {
    throw new Error("API 請求失敗");
  }

  return res.json();
}
