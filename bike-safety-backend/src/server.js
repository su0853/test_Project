// 引入套件
const express = require('express');
const cors = require('cors');
const db = require('./db');  // <-- 加到最上面 require 區域


const accidentsRouter = require('./routes/accidents'); // 引入事故相關路由
// 建立一個 Express 應用程式
const app = express();

// 啟用 CORS
app.use(cors());

// 解析 JSON body
app.use(express.json());
// 使用事故相關路由，路徑前綴為 /accidents
app.use('/accidents', accidentsRouter);

// 健康檢查 API
app.get('/ping', (req, res) => {
  res.json({
    status: 'ok',
    message: 'bike-safety backend is running',
    time: new Date().toISOString(),
  });
});



app.get('/db-test', async (req, res) => {
  try {
    const result = await db.query('SELECT NOW()');
    res.json({
      status: 'ok',
      db_time: result.rows[0].now,
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});


// 啟動 server
const PORT = 3000;
app.listen(PORT, () => {
  console.log(`Server running at http://localhost:${PORT}`);
});
