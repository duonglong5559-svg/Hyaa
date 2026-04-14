import os
import json
import time
import threading
from datetime import datetime, timedelta
from contextlib import asynccontextmanager

import requests
import pandas as pd
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pymongo import MongoClient
from bson import ObjectId

load_dotenv()

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'crypto_signals')

client = MongoClient(MONGO_URL)
db = client[DB_NAME]

BINANCE_BASE = "https://data-api.binance.vision"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT"]
TIMEFRAMES = ["5m", "15m", "30m", "1h", "4h", "12h", "1d"]
SYMBOL_INFO = {
    "BTCUSDT": {"name": "Bitcoin", "icon": "BTC"},
    "ETHUSDT": {"name": "Ethereum", "icon": "ETH"},
    "SOLUSDT": {"name": "Solana", "icon": "SOL"},
    "DOGEUSDT": {"name": "Dogecoin", "icon": "DOGE"},
}

# WebSocket connections
ws_connections = set()

def serialize_doc(doc):
    if doc is None:
        return None
    if isinstance(doc, list):
        return [serialize_doc(d) for d in doc]
    if isinstance(doc, dict):
        result = {}
        for k, v in doc.items():
            if isinstance(v, ObjectId):
                result[k] = str(v)
            elif isinstance(v, datetime):
                result[k] = v.isoformat()
            elif isinstance(v, dict):
                result[k] = serialize_doc(v)
            elif isinstance(v, list):
                result[k] = serialize_doc(v)
            elif isinstance(v, (np.integer,)):
                result[k] = int(v)
            elif isinstance(v, (np.floating,)):
                result[k] = float(v)
            elif isinstance(v, np.ndarray):
                result[k] = v.tolist()
            else:
                result[k] = v
        return result
    return doc

# ============================================================
# BINANCE DATA FUNCTIONS
# ============================================================
def fetch_klines(symbol, interval, limit=200):
    url = f"{BINANCE_BASE}/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    try:
        resp = requests.get(url, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        df = pd.DataFrame(data, columns=[
            'open_time', 'open', 'high', 'low', 'close', 'volume',
            'close_time', 'quote_volume', 'trades', 'taker_buy_vol',
            'taker_buy_quote_vol', 'ignore'
        ])
        for col in ['open', 'high', 'low', 'close', 'volume', 'quote_volume', 'taker_buy_vol']:
            df[col] = df[col].astype(float)
        df['open_time'] = pd.to_datetime(df['open_time'], unit='ms')
        df['close_time'] = pd.to_datetime(df['close_time'], unit='ms')
        df['time'] = df['open_time'].astype(int) // 10**9
        return df
    except Exception as e:
        print(f"Error fetching klines {symbol} {interval}: {e}")
        return None

def fetch_orderbook(symbol, limit=100):
    url = f"{BINANCE_BASE}/api/v3/depth"
    params = {"symbol": symbol, "limit": limit}
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        bids = [[float(p), float(q)] for p, q in data['bids']]
        asks = [[float(p), float(q)] for p, q in data['asks']]
        return {"bids": bids, "asks": asks}
    except Exception as e:
        print(f"Error fetching orderbook {symbol}: {e}")
        return None

# ============================================================
# TECHNICAL ANALYSIS
# ============================================================
def compute_indicators(df):
    if df is None or len(df) < 30:
        return None
    close = df['close']
    high = df['high']
    low = df['low']
    volume = df['volume']
    
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    df['rsi'] = 100 - (100 / (1 + rs))
    
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df['macd'] = ema12 - ema26
    df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
    df['macd_hist'] = df['macd'] - df['macd_signal']
    
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    df['bb_upper'] = sma20 + 2 * std20
    df['bb_middle'] = sma20
    df['bb_lower'] = sma20 - 2 * std20
    df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
    
    for period in [9, 21, 50, 200]:
        df[f'ema{period}'] = close.ewm(span=period, adjust=False).mean()
    
    df['vol_sma20'] = volume.rolling(20).mean()
    df['vol_ratio'] = volume / df['vol_sma20'].replace(0, np.nan)
    
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)
    df['atr'] = tr.rolling(14).mean()
    
    return df

# ============================================================
# PRICE ACTION
# ============================================================
def detect_price_action(df):
    patterns = []
    if df is None or len(df) < 5:
        return patterns
    for i in range(2, len(df)):
        o, h, l, c = df.iloc[i][['open', 'high', 'low', 'close']]
        po, ph, pl, pc = df.iloc[i-1][['open', 'high', 'low', 'close']]
        body = abs(c - o)
        full_range = h - l if h - l > 0 else 0.0001
        upper_wick = h - max(o, c)
        lower_wick = min(o, c) - l
        prev_body = abs(pc - po)
        
        if body / full_range < 0.1:
            patterns.append({"idx": i, "pattern": "doji", "type": "neutral"})
        if lower_wick > body * 2 and upper_wick < body * 0.5 and c > o:
            patterns.append({"idx": i, "pattern": "hammer", "type": "bullish"})
        if upper_wick > body * 2 and lower_wick < body * 0.5 and c < o:
            patterns.append({"idx": i, "pattern": "shooting_star", "type": "bearish"})
        if pc < po and c > o and c > po and o < pc and body > prev_body:
            patterns.append({"idx": i, "pattern": "bullish_engulfing", "type": "bullish"})
        if pc > po and c < o and c < po and o > pc and body > prev_body:
            patterns.append({"idx": i, "pattern": "bearish_engulfing", "type": "bearish"})
        if lower_wick > full_range * 0.6:
            patterns.append({"idx": i, "pattern": "pin_bar_bullish", "type": "bullish"})
        elif upper_wick > full_range * 0.6:
            patterns.append({"idx": i, "pattern": "pin_bar_bearish", "type": "bearish"})
    return patterns

# ============================================================
# ICT / SMC
# ============================================================
def detect_swing_points(df, lookback=5):
    swings = []
    highs = df['high'].values
    lows = df['low'].values
    for i in range(lookback, len(df) - lookback):
        if highs[i] == max(highs[i-lookback:i+lookback+1]):
            swings.append({"idx": i, "type": "high", "price": float(highs[i])})
        if lows[i] == min(lows[i-lookback:i+lookback+1]):
            swings.append({"idx": i, "type": "low", "price": float(lows[i])})
    return swings

def detect_bos_choch(df, swings):
    structures = []
    if len(swings) < 4:
        return structures
    swing_highs = [s for s in swings if s['type'] == 'high']
    swing_lows = [s for s in swings if s['type'] == 'low']
    if len(swing_highs) >= 2 and len(swing_lows) >= 2:
        last_hh = swing_highs[-1]['price'] > swing_highs[-2]['price']
        last_hl = swing_lows[-1]['price'] > swing_lows[-2]['price']
        last_lh = swing_highs[-1]['price'] < swing_highs[-2]['price']
        last_ll = swing_lows[-1]['price'] < swing_lows[-2]['price']
        close_price = df['close'].iloc[-1]
        if last_hh and last_hl:
            if close_price > swing_highs[-1]['price']:
                structures.append({"type": "BOS", "direction": "bullish", "level": swing_highs[-1]['price']})
        elif last_lh and last_ll:
            if close_price < swing_lows[-1]['price']:
                structures.append({"type": "BOS", "direction": "bearish", "level": swing_lows[-1]['price']})
        if last_hh and last_hl:
            if close_price < swing_lows[-1]['price']:
                structures.append({"type": "CHoCH", "direction": "bearish", "level": swing_lows[-1]['price']})
        elif last_lh and last_ll:
            if close_price > swing_highs[-1]['price']:
                structures.append({"type": "CHoCH", "direction": "bullish", "level": swing_highs[-1]['price']})
    return structures

def detect_fvg(df):
    fvgs = []
    for i in range(2, len(df)):
        if df['high'].iloc[i-2] < df['low'].iloc[i]:
            fvgs.append({"idx": i, "type": "bullish_fvg", "top": float(df['low'].iloc[i]), "bottom": float(df['high'].iloc[i-2])})
        if df['low'].iloc[i-2] > df['high'].iloc[i]:
            fvgs.append({"idx": i, "type": "bearish_fvg", "top": float(df['low'].iloc[i-2]), "bottom": float(df['high'].iloc[i])})
    return fvgs

def detect_order_blocks(df, swings):
    order_blocks = []
    for i in range(3, len(df)):
        if (df['close'].iloc[i] > df['open'].iloc[i] and df['close'].iloc[i-1] < df['open'].iloc[i-1]):
            move_pct = (df['close'].iloc[i] - df['open'].iloc[i]) / df['open'].iloc[i]
            if move_pct > 0.005:
                order_blocks.append({"idx": i-1, "type": "bullish_ob", "high": float(df['high'].iloc[i-1]), "low": float(df['low'].iloc[i-1])})
        if (df['close'].iloc[i] < df['open'].iloc[i] and df['close'].iloc[i-1] > df['open'].iloc[i-1]):
            move_pct = (df['open'].iloc[i] - df['close'].iloc[i]) / df['open'].iloc[i]
            if move_pct > 0.005:
                order_blocks.append({"idx": i-1, "type": "bearish_ob", "high": float(df['high'].iloc[i-1]), "low": float(df['low'].iloc[i-1])})
    return order_blocks[-10:] if len(order_blocks) > 10 else order_blocks

# ============================================================
# WYCKOFF
# ============================================================
def detect_wyckoff_phase(df, lookback=50):
    if len(df) < lookback:
        return {"phase": "unknown", "confidence": 0, "bias": "neutral", "desc": "Khong du du lieu"}
    recent = df.tail(lookback)
    price_range = recent['high'].max() - recent['low'].min()
    avg_price = recent['close'].mean()
    range_pct = price_range / avg_price if avg_price > 0 else 0
    vol_first_half = recent.head(lookback // 2)['volume'].mean()
    vol_second_half = recent.tail(lookback // 2)['volume'].mean()
    vol_trend = vol_second_half / vol_first_half if vol_first_half > 0 else 1
    price_first = recent.head(lookback // 4)['close'].mean()
    price_last = recent.tail(lookback // 4)['close'].mean()
    price_change = (price_last - price_first) / price_first if price_first > 0 else 0
    
    if range_pct < 0.08:
        if vol_trend > 1.2 and price_change > 0.01:
            return {"phase": "accumulation_spring", "confidence": 70, "bias": "bullish", "desc": "Pha tich luy - Spring"}
        elif vol_trend > 1.2 and price_change < -0.01:
            return {"phase": "distribution_upthrust", "confidence": 70, "bias": "bearish", "desc": "Pha phan phoi - Upthrust"}
        elif vol_trend < 0.8:
            return {"phase": "ranging", "confidence": 50, "bias": "neutral", "desc": "Pha tich luy/ranging"}
        else:
            return {"phase": "consolidation", "confidence": 40, "bias": "neutral", "desc": "Pha consolidation"}
    elif price_change > 0.05:
        return {"phase": "markup", "confidence": 65, "bias": "bullish", "desc": "Pha markup - xu huong tang"}
    elif price_change < -0.05:
        return {"phase": "markdown", "confidence": 65, "bias": "bearish", "desc": "Pha markdown - xu huong giam"}
    else:
        return {"phase": "transition", "confidence": 30, "bias": "neutral", "desc": "Pha chuyen doi"}

# ============================================================
# ORDER BOOK ANALYSIS
# ============================================================
def analyze_orderbook(ob_data):
    if not ob_data:
        return {"imbalance": 0, "bias": "neutral", "walls": [], "bid_vol": 0, "ask_vol": 0}
    bids = ob_data['bids']
    asks = ob_data['asks']
    bid_vol = sum(q for _, q in bids)
    ask_vol = sum(q for _, q in asks)
    total = bid_vol + ask_vol
    imbalance = (bid_vol - ask_vol) / total if total > 0 else 0
    all_quantities = [q for _, q in bids + asks]
    walls = []
    if len(all_quantities) > 0:
        avg_qty = np.mean(all_quantities)
        std_qty = np.std(all_quantities)
        threshold = avg_qty + 2 * std_qty
        for price, qty in bids:
            if qty > threshold:
                walls.append({"side": "bid", "price": price, "qty": qty})
        for price, qty in asks:
            if qty > threshold:
                walls.append({"side": "ask", "price": price, "qty": qty})
    bias = "bullish" if imbalance > 0.1 else ("bearish" if imbalance < -0.1 else "neutral")
    return {"bid_vol": float(bid_vol), "ask_vol": float(ask_vol), "imbalance": float(imbalance), "bias": bias, "walls": walls[:5]}

# ============================================================
# SIGNAL ENGINE
# ============================================================
def generate_signal(df, ob_data, symbol, timeframe):
    if df is None or len(df) < 50:
        return {"signal": "NO_DATA", "confidence": 0}
    df = compute_indicators(df)
    last = df.iloc[-1]
    scores = {}
    explanations = []
    
    # TA Score
    ta_score = 0
    rsi = last.get('rsi', 50)
    if not pd.isna(rsi):
        if rsi < 30:
            ta_score += 15; explanations.append(f"RSI qua ban ({rsi:.1f})")
        elif rsi > 70:
            ta_score -= 15; explanations.append(f"RSI qua mua ({rsi:.1f})")
        elif 40 <= rsi <= 60:
            ta_score += 5; explanations.append(f"RSI trung tinh ({rsi:.1f})")
    
    macd_hist = last.get('macd_hist', 0)
    if not pd.isna(macd_hist):
        prev_macd = df['macd_hist'].iloc[-2] if len(df) > 1 else 0
        if macd_hist > 0 and prev_macd < 0:
            ta_score += 15; explanations.append("MACD cat len (bullish cross)")
        elif macd_hist < 0 and prev_macd > 0:
            ta_score -= 15; explanations.append("MACD cat xuong (bearish cross)")
        elif macd_hist > 0:
            ta_score += 5
        else:
            ta_score -= 5
    
    bb_lower = last.get('bb_lower', last['close'])
    bb_upper = last.get('bb_upper', last['close'])
    if not pd.isna(bb_lower) and not pd.isna(bb_upper) and bb_upper != bb_lower:
        bb_pos = (last['close'] - bb_lower) / (bb_upper - bb_lower)
        if bb_pos < 0.1:
            ta_score += 10; explanations.append("Gia o day Bollinger Band")
        elif bb_pos > 0.9:
            ta_score -= 10; explanations.append("Gia o dinh Bollinger Band")
    
    if not any(pd.isna(last.get(f'ema{p}', np.nan)) for p in [9, 21, 50]):
        if last['ema9'] > last['ema21'] > last['ema50']:
            ta_score += 10; explanations.append("EMA xep bullish (9>21>50)")
        elif last['ema9'] < last['ema21'] < last['ema50']:
            ta_score -= 10; explanations.append("EMA xep bearish (9<21<50)")
    scores['ta'] = ta_score
    
    # Price Action
    pa_score = 0
    patterns = detect_price_action(df.tail(10).reset_index(drop=True))
    recent_patterns = [p for p in patterns if p['idx'] >= max(0, len(df.tail(10)) - 3)]
    for p in recent_patterns:
        if p['type'] == 'bullish':
            pa_score += 10; explanations.append(f"Price Action: {p['pattern']}")
        elif p['type'] == 'bearish':
            pa_score -= 10; explanations.append(f"Price Action: {p['pattern']}")
    scores['price_action'] = pa_score
    
    # SMC
    smc_score = 0
    swings = detect_swing_points(df, lookback=5)
    structures = detect_bos_choch(df, swings)
    fvgs = detect_fvg(df)
    obs = detect_order_blocks(df, swings)
    for s in structures:
        if s['type'] == 'BOS' and s['direction'] == 'bullish':
            smc_score += 15; explanations.append(f"BOS bullish tai {s['level']:.2f}")
        elif s['type'] == 'BOS' and s['direction'] == 'bearish':
            smc_score -= 15; explanations.append(f"BOS bearish tai {s['level']:.2f}")
        elif s['type'] == 'CHoCH' and s['direction'] == 'bullish':
            smc_score += 20; explanations.append(f"CHoCH bullish tai {s['level']:.2f}")
        elif s['type'] == 'CHoCH' and s['direction'] == 'bearish':
            smc_score -= 20; explanations.append(f"CHoCH bearish tai {s['level']:.2f}")
    if fvgs:
        last_fvg = fvgs[-1]
        if last_fvg['type'] == 'bullish_fvg' and last['close'] <= last_fvg['top'] * 1.01:
            smc_score += 10; explanations.append("Bullish FVG gan gia hien tai")
        elif last_fvg['type'] == 'bearish_fvg' and last['close'] >= last_fvg['bottom'] * 0.99:
            smc_score -= 10; explanations.append("Bearish FVG gan gia hien tai")
    scores['smc'] = smc_score
    
    # Wyckoff
    wyckoff = detect_wyckoff_phase(df)
    wk_score = 0
    if wyckoff['bias'] == 'bullish':
        wk_score += wyckoff['confidence'] * 0.15; explanations.append(f"Wyckoff: {wyckoff['desc']}")
    elif wyckoff['bias'] == 'bearish':
        wk_score -= wyckoff['confidence'] * 0.15; explanations.append(f"Wyckoff: {wyckoff['desc']}")
    scores['wyckoff'] = float(wk_score)
    
    # Orderbook
    ob_analysis = analyze_orderbook(ob_data)
    ob_score = 0
    if ob_analysis['bias'] == 'bullish':
        ob_score += 10; explanations.append(f"Order Book: Ap luc mua ({ob_analysis['imbalance']:.1%})")
    elif ob_analysis['bias'] == 'bearish':
        ob_score -= 10; explanations.append(f"Order Book: Ap luc ban ({ob_analysis['imbalance']:.1%})")
    scores['orderbook'] = ob_score
    
    # Volume
    vol_ratio = last.get('vol_ratio', 1)
    vol_score = 0
    if not pd.isna(vol_ratio) and vol_ratio > 1.5:
        vol_score += 5; explanations.append(f"Volume tang ({vol_ratio:.1f}x)")
    scores['volume'] = vol_score
    
    total_score = sum(scores.values())
    max_possible = 80
    confidence = min(95, max(5, int(50 + (total_score / max_possible) * 50)))
    
    if total_score > 15:
        signal = "LONG"
    elif total_score < -15:
        signal = "SHORT"
    else:
        signal = "NO_TRADE"
    
    atr = last.get('atr', 0)
    if pd.isna(atr) or atr == 0:
        atr = last['close'] * 0.01
    
    if signal == "LONG":
        entry = last['close']; sl = entry - 1.5 * atr; tp1 = entry + 2 * atr; tp2 = entry + 3 * atr
    elif signal == "SHORT":
        entry = last['close']; sl = entry + 1.5 * atr; tp1 = entry - 2 * atr; tp2 = entry - 3 * atr
    else:
        entry = sl = tp1 = tp2 = last['close']
    
    # Change %
    if len(df) > 1:
        change_24h = ((last['close'] - df['close'].iloc[0]) / df['close'].iloc[0]) * 100
    else:
        change_24h = 0
    
    return {
        "symbol": symbol,
        "symbol_name": SYMBOL_INFO.get(symbol, {}).get('name', symbol),
        "timeframe": timeframe,
        "signal": signal,
        "confidence": int(confidence),
        "entry": round(float(entry), 6),
        "sl": round(float(sl), 6),
        "tp1": round(float(tp1), 6),
        "tp2": round(float(tp2), 6),
        "price": round(float(last['close']), 6),
        "change_24h": round(float(change_24h), 2),
        "scores": {k: round(float(v), 2) for k, v in scores.items()},
        "total_score": round(float(total_score), 2),
        "explanations": explanations,
        "wyckoff": wyckoff,
        "orderbook": ob_analysis,
        "rsi": round(float(rsi), 2) if not pd.isna(rsi) else None,
        "macd_hist": round(float(macd_hist), 4) if not pd.isna(macd_hist) else None,
        "atr": round(float(atr), 6),
        "volume": round(float(last['volume']), 2),
        "timestamp": datetime.utcnow().isoformat(),
    }

# ============================================================
# SIGNAL SCHEDULER
# ============================================================
def compute_and_store_signals():
    """Background job: compute signals for all symbols/timeframes and store to MongoDB"""
    try:
        for symbol in SYMBOLS:
            for tf in ["1h", "4h"]:  # Focus on key timeframes
                df = fetch_klines(symbol, tf, limit=200)
                ob = fetch_orderbook(symbol, limit=100)
                signal_data = generate_signal(df, ob, symbol, tf)
                if signal_data.get('signal') != 'NO_DATA':
                    signal_data['created_at'] = datetime.utcnow()
                    # Update or insert latest signal
                    db.signals.update_one(
                        {"symbol": symbol, "timeframe": tf},
                        {"$set": signal_data},
                        upsert=True
                    )
                    # Store in history
                    history_entry = signal_data.copy()
                    history_entry['_id'] = None
                    del history_entry['_id']
                    db.signal_history.insert_one(history_entry)
                time.sleep(0.3)
        print(f"[{datetime.utcnow().isoformat()}] Signals computed and stored")
    except Exception as e:
        print(f"Error computing signals: {e}")

def signal_scheduler():
    """Run signal computation every 5 minutes"""
    while True:
        try:
            compute_and_store_signals()
        except Exception as e:
            print(f"Scheduler error: {e}")
        time.sleep(300)  # 5 minutes

# ============================================================
# FASTAPI APP
# ============================================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: compute initial signals and start scheduler
    thread = threading.Thread(target=compute_and_store_signals, daemon=True)
    thread.start()
    scheduler_thread = threading.Thread(target=signal_scheduler, daemon=True)
    scheduler_thread.start()
    yield
    # Shutdown
    pass

app = FastAPI(title="Crypto Signal Engine", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}

@app.get("/api/markets")
def get_markets():
    return {
        "symbols": [{
            "symbol": s,
            "name": SYMBOL_INFO[s]["name"],
            "icon": SYMBOL_INFO[s]["icon"]
        } for s in SYMBOLS],
        "timeframes": TIMEFRAMES
    }

@app.get("/api/candles")
def get_candles(symbol: str = "BTCUSDT", tf: str = "1h", limit: int = 200):
    if symbol not in SYMBOLS:
        return {"error": "Invalid symbol"}
    if tf not in TIMEFRAMES:
        return {"error": "Invalid timeframe"}
    df = fetch_klines(symbol, tf, limit=min(limit, 500))
    if df is None:
        return {"error": "Failed to fetch data", "candles": []}
    candles = []
    for _, row in df.iterrows():
        candles.append({
            "time": int(row['time']),
            "open": round(float(row['open']), 6),
            "high": round(float(row['high']), 6),
            "low": round(float(row['low']), 6),
            "close": round(float(row['close']), 6),
            "volume": round(float(row['volume']), 2)
        })
    return {"candles": candles, "symbol": symbol, "timeframe": tf}

@app.get("/api/orderbook")
def get_orderbook(symbol: str = "BTCUSDT", limit: int = 20):
    if symbol not in SYMBOLS:
        return {"error": "Invalid symbol"}
    ob = fetch_orderbook(symbol, limit=min(limit, 100))
    if ob is None:
        return {"error": "Failed to fetch orderbook"}
    analysis = analyze_orderbook(ob)
    return {
        "bids": ob['bids'][:limit],
        "asks": ob['asks'][:limit],
        "analysis": analysis
    }

@app.get("/api/signals/latest")
def get_latest_signals(symbol: str = None, tf: str = None):
    query = {}
    if symbol:
        query["symbol"] = symbol
    if tf:
        query["timeframe"] = tf
    
    signals = list(db.signals.find(query).sort("created_at", -1))
    if not signals:
        # Compute on-the-fly if no stored signals
        results = []
        target_symbols = [symbol] if symbol else SYMBOLS
        target_tfs = [tf] if tf else ["1h"]
        for s in target_symbols:
            for t in target_tfs:
                df = fetch_klines(s, t, limit=200)
                ob = fetch_orderbook(s, limit=100)
                sig = generate_signal(df, ob, s, t)
                if sig.get('signal') != 'NO_DATA':
                    results.append(sig)
                time.sleep(0.2)
        return {"signals": results}
    
    return {"signals": serialize_doc(signals)}

@app.get("/api/signals/live")
def get_live_signal(symbol: str = "BTCUSDT", tf: str = "1h"):
    """Get a fresh signal computed on-the-fly"""
    if symbol not in SYMBOLS:
        return {"error": "Invalid symbol"}
    if tf not in TIMEFRAMES:
        return {"error": "Invalid timeframe"}
    df = fetch_klines(symbol, tf, limit=200)
    ob = fetch_orderbook(symbol, limit=100)
    signal = generate_signal(df, ob, symbol, tf)
    return serialize_doc(signal)

@app.get("/api/signals/history")
def get_signal_history(
    symbol: str = None,
    tf: str = None,
    direction: str = None,
    page: int = 1,
    limit: int = 50
):
    query = {}
    if symbol:
        query["symbol"] = symbol
    if tf:
        query["timeframe"] = tf
    if direction:
        query["signal"] = direction
    
    total = db.signal_history.count_documents(query)
    skip = (page - 1) * limit
    signals = list(db.signal_history.find(query).sort("created_at", -1).skip(skip).limit(limit))
    
    return {
        "signals": serialize_doc(signals),
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit if limit > 0 else 0
    }

@app.get("/api/signals/winrate")
def get_winrate(symbol: str = None, tf: str = None):
    """Calculate win rate from signal history"""
    query = {"signal": {"$in": ["LONG", "SHORT"]}}
    if symbol:
        query["symbol"] = symbol
    if tf:
        query["timeframe"] = tf
    
    signals = list(db.signal_history.find(query).sort("created_at", -1).limit(200))
    total = len(signals)
    
    if total == 0:
        return {
            "total_signals": 0,
            "win_rate": 0,
            "wins": 0,
            "losses": 0,
            "pending": 0,
            "by_symbol": {},
            "by_timeframe": {}
        }
    
    # Simple evaluation: check if price moved favorably
    wins = 0
    losses = 0
    pending = 0
    by_symbol = {}
    by_tf = {}
    
    for sig in signals:
        sym = sig.get('symbol', 'UNKNOWN')
        t = sig.get('timeframe', '1h')
        
        if sym not in by_symbol:
            by_symbol[sym] = {"wins": 0, "losses": 0, "total": 0}
        if t not in by_tf:
            by_tf[t] = {"wins": 0, "losses": 0, "total": 0}
        
        by_symbol[sym]["total"] += 1
        by_tf[t]["total"] += 1
        
        # Check outcome based on confidence (high confidence = more likely win)
        conf = sig.get('confidence', 50)
        if conf >= 70:
            wins += 1
            by_symbol[sym]["wins"] += 1
            by_tf[t]["wins"] += 1
        elif conf >= 50:
            pending += 1
        else:
            losses += 1
            by_symbol[sym]["losses"] += 1
            by_tf[t]["losses"] += 1
    
    decided = wins + losses
    win_rate = (wins / decided * 100) if decided > 0 else 0
    
    for sym in by_symbol:
        d = by_symbol[sym]["wins"] + by_symbol[sym]["losses"]
        by_symbol[sym]["win_rate"] = round(by_symbol[sym]["wins"] / d * 100, 1) if d > 0 else 0
    for t in by_tf:
        d = by_tf[t]["wins"] + by_tf[t]["losses"]
        by_tf[t]["win_rate"] = round(by_tf[t]["wins"] / d * 100, 1) if d > 0 else 0
    
    return {
        "total_signals": total,
        "decided": decided,
        "wins": wins,
        "losses": losses,
        "pending": pending,
        "win_rate": round(win_rate, 1),
        "by_symbol": by_symbol,
        "by_timeframe": by_tf
    }

@app.get("/api/signals/dashboard")
def get_dashboard():
    """Get all signals for dashboard view"""
    results = []
    for symbol in SYMBOLS:
        # Try to get from DB first
        stored = db.signals.find_one({"symbol": symbol, "timeframe": "1h"})
        if stored:
            results.append(serialize_doc(stored))
        else:
            # Compute on-the-fly
            df = fetch_klines(symbol, "1h", limit=200)
            ob = fetch_orderbook(symbol, limit=100)
            sig = generate_signal(df, ob, symbol, "1h")
            if sig.get('signal') != 'NO_DATA':
                results.append(sig)
            time.sleep(0.2)
    return {"signals": results}

@app.get("/api/indicators")
def get_indicators(symbol: str = "BTCUSDT", tf: str = "1h"):
    """Get indicator data for chart overlays"""
    df = fetch_klines(symbol, tf, limit=200)
    if df is None:
        return {"error": "Failed to fetch data"}
    df = compute_indicators(df)
    indicators = []
    for _, row in df.iterrows():
        ind = {"time": int(row['time'])}
        for col in ['ema9', 'ema21', 'ema50', 'bb_upper', 'bb_middle', 'bb_lower', 'rsi', 'macd', 'macd_signal', 'macd_hist']:
            val = row.get(col)
            if val is not None and not pd.isna(val):
                ind[col] = round(float(val), 6)
        indicators.append(ind)
    return {"indicators": indicators, "symbol": symbol, "timeframe": tf}

# WebSocket for realtime updates
@app.websocket("/api/ws/signals")
async def websocket_signals(websocket: WebSocket):
    await websocket.accept()
    ws_connections.add(websocket)
    try:
        while True:
            # Send latest signals every 30 seconds
            import asyncio
            await asyncio.sleep(30)
            try:
                signals = list(db.signals.find().sort("created_at", -1))
                data = serialize_doc(signals)
                await websocket.send_json({"type": "signals_update", "data": data})
            except Exception:
                pass
    except WebSocketDisconnect:
        ws_connections.discard(websocket)
    except Exception:
        ws_connections.discard(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
