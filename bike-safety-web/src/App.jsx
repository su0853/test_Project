import AccidentMap from "./components/AccidentMap";

function App() {
  return (
    <div style={{ padding: "20px", height: "100vh" }}>
      <h1>自行車道路風險分析系統</h1>
      <p>React 前端啟動成功！下面是 Google 地圖：</p>

      <AccidentMap />
    </div>
  );
}

export default App;
