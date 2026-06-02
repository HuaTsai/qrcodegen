const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000";
const V1 = `${API_BASE}/api/v1`;

export interface QRCode {
  token: string;
  url: string;
  short_url: string;
  valid: boolean;
}

export interface Analytics {
  token: string;
  url: string;
  short_url: string;
  total_visits: number;
}

export interface QRCodeListItem {
  token: string;
  url: string;
  short_url: string;
  total_visits: number;
}

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => null);
    throw new Error(body?.detail ?? `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  create(url: string): Promise<QRCode> {
    return fetch(`${V1}/qrcodes/create`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    }).then((r) => handle<QRCode>(r));
  },

  list(): Promise<QRCodeListItem[]> {
    return fetch(`${V1}/qrcodes`).then((r) => handle<QRCodeListItem[]>(r));
  },

  analytics(token: string): Promise<Analytics> {
    return fetch(`${V1}/qrcodes/${token}/analytics`).then((r) =>
      handle<Analytics>(r),
    );
  },

  remove(token: string): Promise<void> {
    return fetch(`${V1}/qrcodes/${token}`, { method: "DELETE" }).then((r) => {
      if (!r.ok) throw new Error(`Delete failed (${r.status})`);
    });
  },

  // QR 圖片直接當 <img src> 用,瀏覽器顯示圖片不受 CORS 限制
  imageUrl(token: string): string {
    return `${V1}/qrcodes/${token}/image`;
  },
};
