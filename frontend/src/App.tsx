import { useCallback, useEffect, useState } from "react";
import { api, type QRCode, type QRCodeListItem } from "./api";
import "./App.css";

function App() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<QRCode | null>(null);
  const [history, setHistory] = useState<QRCodeListItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const loadHistory = useCallback(async () => {
    try {
      setHistory(await api.list());
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, []);

  // 初次載入
  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  // 切回這個分頁時自動重撈(scan_count 在伺服器端會變動)
  useEffect(() => {
    window.addEventListener("focus", loadHistory);
    return () => window.removeEventListener("focus", loadHistory);
  }, [loadHistory]);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setResult(null);
    setLoading(true);
    try {
      setResult(await api.create(url));
      setUrl("");
      await loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setLoading(false);
    }
  }

  async function handleDelete(token: string) {
    setError(null);
    const prev = history;
    // 樂觀更新:先從畫面移除,失敗再 rollback
    setHistory((h) => h.filter((x) => x.token !== token));
    if (result?.token === token) setResult(null);
    try {
      await api.remove(token);
    } catch (err) {
      setHistory(prev);
      setError(err instanceof Error ? err.message : String(err));
    }
  }

  // 造訪次數從歷史清單衍生,維持單一資料來源(會隨 focus 重撈而更新)
  const resultVisits = result
    ? history.find((h) => h.token === result.token)?.total_visits
    : undefined;

  return (
    <main className="app">
      <h1>QR Code Generator</h1>

      <form className="create-form" onSubmit={handleCreate}>
        <input
          type="url"
          required
          placeholder="https://example.com"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <button type="submit" disabled={loading}>
          {loading ? "產生中…" : "產生 QR Code"}
        </button>
      </form>

      {error && <p className="error">⚠ {error}</p>}

      {result && (
        <section className="result">
          <img
            className="qr"
            src={api.imageUrl(result.token)}
            alt={`QR code for ${result.url}`}
          />
          <dl>
            <dt>原始網址</dt>
            <dd>{result.url}</dd>
            <dt>短網址</dt>
            <dd>
              <a href={result.short_url} target="_blank" rel="noreferrer">
                {result.short_url}
              </a>
            </dd>
            <dt>造訪次數</dt>
            <dd>{resultVisits ?? 0}</dd>
          </dl>
        </section>
      )}

      <section className="history">
        <h2>歷史紀錄</h2>
        {history.length === 0 ? (
          <p className="muted">尚無紀錄</p>
        ) : (
          <ul>
            {history.map((item) => (
              <li key={item.token}>
                <img className="thumb" src={api.imageUrl(item.token)} alt="" />
                <div className="meta">
                  <a href={item.short_url} target="_blank" rel="noreferrer">
                    {item.short_url}
                  </a>
                  <span className="muted">{item.url}</span>
                  <span className="muted">{item.total_visits} 次造訪</span>
                </div>
                <button
                  className="delete"
                  type="button"
                  onClick={() => handleDelete(item.token)}
                >
                  刪除
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}

export default App;
