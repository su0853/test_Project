const db = require('../db');

// GET /accidents/nearby?lat=&lon=&radius=
async function getNearbyAccidents(req, res) {
  try {
    // 從 query string 拿參數
    const { lat, lon, radius } = req.query;

    // 基本檢查：lat / lon 必填
    const latNum = parseFloat(lat);
    const lonNum = parseFloat(lon);
    const radiusNum = radius ? parseFloat(radius) : 200; // 預設 200 公尺

    if (Number.isNaN(latNum) || Number.isNaN(lonNum)) {
      return res.status(400).json({
        error: 'lat 和 lon 必須提供且為數字',
      });
    }

    if (Number.isNaN(radiusNum) || radiusNum <= 0) {
      return res.status(400).json({
        error: 'radius 必須為正數（單位：公尺）',
      });
    }

    // SQL：用 ST_DWithin + geography 查附近事故
    const sql = `
      SELECT
        id,
        case_type,
        accident_datetime,
        location,
        death_count,
        injury_count,
        lon,
        lat,
        risk_score,
        ST_Distance(
          geom::geography,
          ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography
        ) AS distance_m
      FROM accidents
      WHERE geom IS NOT NULL
        AND ST_DWithin(
          geom::geography,
          ST_SetSRID(ST_MakePoint($1, $2), 4326)::geography,
          $3
        )
      ORDER BY distance_m ASC
      LIMIT 400;
    `;

    // 參數一定要使用 $1, $2, $3，防止 SQL injection
    const result = await db.query(sql, [lonNum, latNum, radiusNum]);

    return res.json({
      params: { lat: latNum, lon: lonNum, radius: radiusNum },
      count: result.rowCount,
      data: result.rows,
    });
  } catch (err) {
    console.error('getNearbyAccidents error:', err);
    return res.status(500).json({
      error: 'Internal server error',
      detail: err.message,
    });
  }
}

module.exports = {
  getNearbyAccidents,
};
