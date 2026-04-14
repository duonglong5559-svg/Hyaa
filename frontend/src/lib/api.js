const API_BASE = process.env.REACT_APP_BACKEND_URL || '';

export async function fetchAPI(endpoint, options = {}) {
  try {
    const url = `${API_BASE}${endpoint}`;
    const resp = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    return await resp.json();
  } catch (err) {
    console.error(`API Error [${endpoint}]:`, err);
    throw err;
  }
}

export const api = {
  health: () => fetchAPI('/api/health'),
  markets: () => fetchAPI('/api/markets'),
  candles: (symbol, tf, limit = 200) => fetchAPI(`/api/candles?symbol=${symbol}&tf=${tf}&limit=${limit}`),
  orderbook: (symbol, limit = 20) => fetchAPI(`/api/orderbook?symbol=${symbol}&limit=${limit}`),
  latestSignals: (symbol, tf) => {
    let q = '/api/signals/latest?';
    if (symbol) q += `symbol=${symbol}&`;
    if (tf) q += `tf=${tf}&`;
    return fetchAPI(q);
  },
  liveSignal: (symbol, tf) => fetchAPI(`/api/signals/live?symbol=${symbol}&tf=${tf}`),
  dashboard: () => fetchAPI('/api/signals/dashboard'),
  signalHistory: (params = {}) => {
    const q = new URLSearchParams();
    if (params.symbol) q.set('symbol', params.symbol);
    if (params.tf) q.set('tf', params.tf);
    if (params.direction) q.set('direction', params.direction);
    if (params.page) q.set('page', params.page);
    if (params.limit) q.set('limit', params.limit);
    return fetchAPI(`/api/signals/history?${q.toString()}`);
  },
  winrate: (symbol, tf) => {
    let q = '/api/signals/winrate?';
    if (symbol) q += `symbol=${symbol}&`;
    if (tf) q += `tf=${tf}&`;
    return fetchAPI(q);
  },
  indicators: (symbol, tf) => fetchAPI(`/api/indicators?symbol=${symbol}&tf=${tf}`),
};
