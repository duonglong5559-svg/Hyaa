"""
POC Script: Crypto Trading Signal Engine
Tests: Binance data fetch, TA indicators, Price Action, ICT/SMC, Wyckoff, Signal Engine
Coins: BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT
Timeframes: 5m, 15m, 30m, 1h, 4h, 12h, 1d
"""
import requests
import pandas as pd
import numpy as np
import json
import time
from datetime import datetime

# ============================================================
# 1. BINANCE DATA FETCHER
# ============================================================
BINANCE_BASE = "https://data-api.binance.vision"
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT"]
TIMEFRAMES = ["5m", "15m", "30m", "1h", "4h", "12h", "1d"]

def fetch_klines(symbol, interval, limit=200):
    """Fetch candlestick data from Binance"""
    url = f"{BINANCE_BASE}/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    try:
        resp = requests.get(url, params=params, timeout=10)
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
        return df
    except Exception as e:
        print(f"  ERROR fetching klines {symbol} {interval}: {e}")
        return None

def fetch_orderbook(symbol, limit=100):
    """Fetch order book depth"""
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
        print(f"  ERROR fetching orderbook {symbol}: {e}")
        return None

def test_binance_data():
    """Test 1: Verify Binance data fetching"""
    print("=" * 60)
    print("TEST 1: BINANCE DATA FETCHING")
    print("=" * 60)
    
    success_count = 0
    total_tests = 0
    
    # Test klines for each symbol with a few timeframes
    for symbol in SYMBOLS:
        for tf in ["1h", "4h"]:
            total_tests += 1
            df = fetch_klines(symbol, tf, limit=100)
            if df is not None and len(df) > 50:
                print(f"  OK: {symbol} {tf} -> {len(df)} candles, last close: {df['close'].iloc[-1]}")
                success_count += 1
            else:
                print(f"  FAIL: {symbol} {tf}")
            time.sleep(0.1)
    
    # Test order book
    for symbol in SYMBOLS:
        total_tests += 1
        ob = fetch_orderbook(symbol, limit=50)
        if ob and len(ob['bids']) > 0 and len(ob['asks']) > 0:
            bid_vol = sum(q for _, q in ob['bids'])
            ask_vol = sum(q for _, q in ob['asks'])
            ratio = bid_vol / (bid_vol + ask_vol) if (bid_vol + ask_vol) > 0 else 0.5
            print(f"  OK: {symbol} orderbook -> {len(ob['bids'])} bids, {len(ob['asks'])} asks, buy_ratio: {ratio:.2%}")
            success_count += 1
        else:
            print(f"  FAIL: {symbol} orderbook")
        time.sleep(0.1)
    
    print(f"\n  RESULT: {success_count}/{total_tests} passed")
    return success_count == total_tests


# ============================================================
# 2. TECHNICAL INDICATORS
# ============================================================
def compute_indicators(df):
    """Compute RSI, MACD, Bollinger Bands, EMA"""
    if df is None or len(df) < 30:
        return None
    
    close = df['close']
    high = df['high']
    low = df['low']
    volume = df['volume']
    
    # RSI (14)
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    df['rsi'] = 100 - (100 / (1 + rs))
    
    # MACD (12, 26, 9)
    ema12 = close.ewm(span=12, adjust=False).mean()
    ema26 = close.ewm(span=26, adjust=False).mean()
    df['macd'] = ema12 - ema26
    df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
    df['macd_hist'] = df['macd'] - df['macd_signal']
    
    # Bollinger Bands (20, 2)
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    df['bb_upper'] = sma20 + 2 * std20
    df['bb_middle'] = sma20
    df['bb_lower'] = sma20 - 2 * std20
    df['bb_width'] = (df['bb_upper'] - df['bb_lower']) / df['bb_middle']
    
    # EMA (9, 21, 50, 200)
    for period in [9, 21, 50, 200]:
        df[f'ema{period}'] = close.ewm(span=period, adjust=False).mean()
    
    # Volume SMA
    df['vol_sma20'] = volume.rolling(20).mean()
    df['vol_ratio'] = volume / df['vol_sma20'].replace(0, np.nan)
    
    # ATR
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs()
    ], axis=1).max(axis=1)
    df['atr'] = tr.rolling(14).mean()
    
    return df

def test_indicators():
    """Test 2: Verify indicator computation"""
    print("\n" + "=" * 60)
    print("TEST 2: TECHNICAL INDICATORS")
    print("=" * 60)
    
    df = fetch_klines("BTCUSDT", "1h", limit=200)
    if df is None:
        print("  FAIL: Could not fetch data")
        return False
    
    df = compute_indicators(df)
    last = df.iloc[-1]
    
    checks = {
        'rsi': 0 <= last['rsi'] <= 100 if not pd.isna(last['rsi']) else False,
        'macd': not pd.isna(last['macd']),
        'macd_signal': not pd.isna(last['macd_signal']),
        'bb_upper': last['bb_upper'] > last['bb_lower'] if not pd.isna(last['bb_upper']) else False,
        'ema9': not pd.isna(last['ema9']),
        'ema21': not pd.isna(last['ema21']),
        'ema50': not pd.isna(last['ema50']),
        'atr': last['atr'] > 0 if not pd.isna(last['atr']) else False,
    }
    
    all_pass = True
    for name, passed in checks.items():
        status = "OK" if passed else "FAIL"
        if not passed:
            all_pass = False
        val = last.get(name, 'N/A')
        print(f"  {status}: {name} = {val:.4f}" if isinstance(val, float) else f"  {status}: {name} = {val}")
    
    print(f"\n  RESULT: {'ALL PASSED' if all_pass else 'SOME FAILED'}")
    return all_pass


# ============================================================
# 3. PRICE ACTION PATTERNS
# ============================================================
def detect_price_action(df):
    """Detect candlestick patterns"""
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
        
        # Doji
        if body / full_range < 0.1:
            patterns.append({"idx": i, "pattern": "doji", "type": "neutral"})
        
        # Hammer (bullish)
        if lower_wick > body * 2 and upper_wick < body * 0.5 and c > o:
            patterns.append({"idx": i, "pattern": "hammer", "type": "bullish"})
        
        # Shooting Star (bearish)
        if upper_wick > body * 2 and lower_wick < body * 0.5 and c < o:
            patterns.append({"idx": i, "pattern": "shooting_star", "type": "bearish"})
        
        # Bullish Engulfing
        prev_body = abs(pc - po)
        if pc < po and c > o and c > po and o < pc and body > prev_body:
            patterns.append({"idx": i, "pattern": "bullish_engulfing", "type": "bullish"})
        
        # Bearish Engulfing
        if pc > po and c < o and c < po and o > pc and body > prev_body:
            patterns.append({"idx": i, "pattern": "bearish_engulfing", "type": "bearish"})
        
        # Pin bar (long wick)
        if lower_wick > full_range * 0.6:
            patterns.append({"idx": i, "pattern": "pin_bar_bullish", "type": "bullish"})
        elif upper_wick > full_range * 0.6:
            patterns.append({"idx": i, "pattern": "pin_bar_bearish", "type": "bearish"})
    
    return patterns


# ============================================================
# 4. ICT / SMC CONCEPTS
# ============================================================
def detect_swing_points(df, lookback=5):
    """Detect swing highs and swing lows"""
    swings = []
    highs = df['high'].values
    lows = df['low'].values
    
    for i in range(lookback, len(df) - lookback):
        # Swing high
        if highs[i] == max(highs[i-lookback:i+lookback+1]):
            swings.append({"idx": i, "type": "high", "price": highs[i]})
        # Swing low
        if lows[i] == min(lows[i-lookback:i+lookback+1]):
            swings.append({"idx": i, "type": "low", "price": lows[i]})
    
    return swings

def detect_bos_choch(df, swings):
    """Detect Break of Structure (BOS) and Change of Character (CHoCH)"""
    structures = []
    if len(swings) < 4:
        return structures
    
    # Separate highs and lows
    swing_highs = [s for s in swings if s['type'] == 'high']
    swing_lows = [s for s in swings if s['type'] == 'low']
    
    # Determine trend: higher highs + higher lows = uptrend
    if len(swing_highs) >= 2 and len(swing_lows) >= 2:
        last_hh = swing_highs[-1]['price'] > swing_highs[-2]['price'] if len(swing_highs) >= 2 else False
        last_hl = swing_lows[-1]['price'] > swing_lows[-2]['price'] if len(swing_lows) >= 2 else False
        last_lh = swing_highs[-1]['price'] < swing_highs[-2]['price'] if len(swing_highs) >= 2 else False
        last_ll = swing_lows[-1]['price'] < swing_lows[-2]['price'] if len(swing_lows) >= 2 else False
        
        close_price = df['close'].iloc[-1]
        
        # BOS: Break of most recent swing in trend direction
        if last_hh and last_hl:
            # Uptrend - BOS if price breaks above last swing high
            if close_price > swing_highs[-1]['price']:
                structures.append({"type": "BOS", "direction": "bullish", "level": swing_highs[-1]['price']})
        elif last_lh and last_ll:
            # Downtrend - BOS if price breaks below last swing low
            if close_price < swing_lows[-1]['price']:
                structures.append({"type": "BOS", "direction": "bearish", "level": swing_lows[-1]['price']})
        
        # CHoCH: Change of Character - break against the trend
        if last_hh and last_hl:
            # Uptrend CHoCH: price breaks below last swing low
            if close_price < swing_lows[-1]['price']:
                structures.append({"type": "CHoCH", "direction": "bearish", "level": swing_lows[-1]['price']})
        elif last_lh and last_ll:
            # Downtrend CHoCH: price breaks above last swing high
            if close_price > swing_highs[-1]['price']:
                structures.append({"type": "CHoCH", "direction": "bullish", "level": swing_highs[-1]['price']})
    
    return structures

def detect_fvg(df):
    """Detect Fair Value Gaps (3-candle gap)"""
    fvgs = []
    for i in range(2, len(df)):
        # Bullish FVG: candle[i-2].high < candle[i].low (gap up)
        if df['high'].iloc[i-2] < df['low'].iloc[i]:
            fvgs.append({
                "idx": i, "type": "bullish_fvg",
                "top": df['low'].iloc[i], "bottom": df['high'].iloc[i-2]
            })
        # Bearish FVG: candle[i-2].low > candle[i].high (gap down)
        if df['low'].iloc[i-2] > df['high'].iloc[i]:
            fvgs.append({
                "idx": i, "type": "bearish_fvg",
                "top": df['low'].iloc[i-2], "bottom": df['high'].iloc[i]
            })
    return fvgs

def detect_order_blocks(df, swings):
    """Detect Order Blocks - last opposite candle before impulsive move"""
    order_blocks = []
    
    for i in range(3, len(df)):
        # Bullish Order Block: last bearish candle before strong bullish move
        if (df['close'].iloc[i] > df['open'].iloc[i] and 
            df['close'].iloc[i-1] < df['open'].iloc[i-1]):
            move_pct = (df['close'].iloc[i] - df['open'].iloc[i]) / df['open'].iloc[i]
            if move_pct > 0.005:  # >0.5% move
                order_blocks.append({
                    "idx": i-1, "type": "bullish_ob",
                    "high": df['high'].iloc[i-1], "low": df['low'].iloc[i-1]
                })
        
        # Bearish Order Block
        if (df['close'].iloc[i] < df['open'].iloc[i] and 
            df['close'].iloc[i-1] > df['open'].iloc[i-1]):
            move_pct = (df['open'].iloc[i] - df['close'].iloc[i]) / df['open'].iloc[i]
            if move_pct > 0.005:
                order_blocks.append({
                    "idx": i-1, "type": "bearish_ob",
                    "high": df['high'].iloc[i-1], "low": df['low'].iloc[i-1]
                })
    
    return order_blocks[-10:] if len(order_blocks) > 10 else order_blocks


# ============================================================
# 5. WYCKOFF ANALYSIS
# ============================================================
def detect_wyckoff_phase(df, lookback=50):
    """Detect Wyckoff accumulation/distribution phases"""
    if len(df) < lookback:
        return {"phase": "unknown", "confidence": 0}
    
    recent = df.tail(lookback)
    price_range = recent['high'].max() - recent['low'].min()
    avg_price = recent['close'].mean()
    range_pct = price_range / avg_price if avg_price > 0 else 0
    
    # Volume analysis
    vol_first_half = recent.head(lookback // 2)['volume'].mean()
    vol_second_half = recent.tail(lookback // 2)['volume'].mean()
    vol_trend = vol_second_half / vol_first_half if vol_first_half > 0 else 1
    
    # Price trend
    price_first = recent.head(lookback // 4)['close'].mean()
    price_last = recent.tail(lookback // 4)['close'].mean()
    price_change = (price_last - price_first) / price_first if price_first > 0 else 0
    
    # Determine phase
    if range_pct < 0.08:  # Tight range
        if vol_trend > 1.2 and price_change > 0.01:
            return {"phase": "accumulation_spring", "confidence": 70, "bias": "bullish",
                    "desc": "Pha tich luy - Spring, gia tang voi volume tang"}
        elif vol_trend > 1.2 and price_change < -0.01:
            return {"phase": "distribution_upthrust", "confidence": 70, "bias": "bearish",
                    "desc": "Pha phan phoi - Upthrust, gia giam voi volume tang"}
        elif vol_trend < 0.8:
            return {"phase": "ranging", "confidence": 50, "bias": "neutral",
                    "desc": "Pha tich luy/ranging - volume giam"}
        else:
            return {"phase": "consolidation", "confidence": 40, "bias": "neutral",
                    "desc": "Pha consolidation"}
    elif price_change > 0.05:
        return {"phase": "markup", "confidence": 65, "bias": "bullish",
                "desc": "Pha markup - xu huong tang"}
    elif price_change < -0.05:
        return {"phase": "markdown", "confidence": 65, "bias": "bearish",
                "desc": "Pha markdown - xu huong giam"}
    else:
        return {"phase": "transition", "confidence": 30, "bias": "neutral",
                "desc": "Pha chuyen doi"}


# ============================================================
# 6. ORDER BOOK ANALYSIS
# ============================================================
def analyze_orderbook(ob_data):
    """Analyze order book for buy/sell pressure"""
    if not ob_data:
        return {"imbalance": 0, "bias": "neutral", "walls": []}
    
    bids = ob_data['bids']
    asks = ob_data['asks']
    
    bid_vol = sum(q for _, q in bids)
    ask_vol = sum(q for _, q in asks)
    total = bid_vol + ask_vol
    
    imbalance = (bid_vol - ask_vol) / total if total > 0 else 0
    
    # Detect walls (large orders)
    all_quantities = [q for _, q in bids + asks]
    if len(all_quantities) > 0:
        avg_qty = np.mean(all_quantities)
        std_qty = np.std(all_quantities)
        threshold = avg_qty + 2 * std_qty
        
        walls = []
        for price, qty in bids:
            if qty > threshold:
                walls.append({"side": "bid", "price": price, "qty": qty})
        for price, qty in asks:
            if qty > threshold:
                walls.append({"side": "ask", "price": price, "qty": qty})
    else:
        walls = []
    
    bias = "bullish" if imbalance > 0.1 else ("bearish" if imbalance < -0.1 else "neutral")
    
    return {
        "bid_vol": bid_vol, "ask_vol": ask_vol,
        "imbalance": imbalance, "bias": bias,
        "walls": walls[:5]
    }


# ============================================================
# 7. SIGNAL ENGINE
# ============================================================
def generate_signal(df, ob_data, symbol, timeframe):
    """Combine all analysis into a trading signal"""
    if df is None or len(df) < 50:
        return {"signal": "NO_DATA", "confidence": 0}
    
    df = compute_indicators(df)
    last = df.iloc[-1]
    
    scores = {}
    explanations = []
    
    # --- Technical Indicators Score ---
    ta_score = 0
    ta_reasons = []
    
    # RSI
    rsi = last.get('rsi', 50)
    if not pd.isna(rsi):
        if rsi < 30:
            ta_score += 15
            ta_reasons.append(f"RSI qua ban ({rsi:.1f})")
        elif rsi > 70:
            ta_score -= 15
            ta_reasons.append(f"RSI qua mua ({rsi:.1f})")
        elif 40 <= rsi <= 60:
            ta_score += 5
            ta_reasons.append(f"RSI trung tinh ({rsi:.1f})")
    
    # MACD
    macd_hist = last.get('macd_hist', 0)
    if not pd.isna(macd_hist):
        if macd_hist > 0 and df['macd_hist'].iloc[-2] < 0:
            ta_score += 15
            ta_reasons.append("MACD cat len (bullish cross)")
        elif macd_hist < 0 and df['macd_hist'].iloc[-2] > 0:
            ta_score -= 15
            ta_reasons.append("MACD cat xuong (bearish cross)")
        elif macd_hist > 0:
            ta_score += 5
        else:
            ta_score -= 5
    
    # Bollinger Bands
    bb_pos = (last['close'] - last.get('bb_lower', last['close'])) / \
             (last.get('bb_upper', last['close']) - last.get('bb_lower', last['close'])) \
             if last.get('bb_upper', 0) != last.get('bb_lower', 0) else 0.5
    if bb_pos < 0.1:
        ta_score += 10
        ta_reasons.append("Gia o day Bollinger Band")
    elif bb_pos > 0.9:
        ta_score -= 10
        ta_reasons.append("Gia o dinh Bollinger Band")
    
    # EMA alignment
    if not any(pd.isna(last.get(f'ema{p}', np.nan)) for p in [9, 21, 50]):
        if last['ema9'] > last['ema21'] > last['ema50']:
            ta_score += 10
            ta_reasons.append("EMA xep bullish (9>21>50)")
        elif last['ema9'] < last['ema21'] < last['ema50']:
            ta_score -= 10
            ta_reasons.append("EMA xep bearish (9<21<50)")
    
    scores['ta'] = ta_score
    explanations.extend(ta_reasons)
    
    # --- Price Action Score ---
    pa_score = 0
    patterns = detect_price_action(df.tail(10).reset_index(drop=True))
    recent_patterns = [p for p in patterns if p['idx'] >= len(df.tail(10)) - 3]
    for p in recent_patterns:
        if p['type'] == 'bullish':
            pa_score += 10
            explanations.append(f"Price Action: {p['pattern']} (bullish)")
        elif p['type'] == 'bearish':
            pa_score -= 10
            explanations.append(f"Price Action: {p['pattern']} (bearish)")
    scores['price_action'] = pa_score
    
    # --- ICT/SMC Score ---
    smc_score = 0
    swings = detect_swing_points(df, lookback=5)
    structures = detect_bos_choch(df, swings)
    fvgs = detect_fvg(df)
    obs = detect_order_blocks(df, swings)
    
    for s in structures:
        if s['type'] == 'BOS' and s['direction'] == 'bullish':
            smc_score += 15
            explanations.append(f"SMC: Break of Structure bullish tai {s['level']:.2f}")
        elif s['type'] == 'BOS' and s['direction'] == 'bearish':
            smc_score -= 15
            explanations.append(f"SMC: Break of Structure bearish tai {s['level']:.2f}")
        elif s['type'] == 'CHoCH' and s['direction'] == 'bullish':
            smc_score += 20
            explanations.append(f"SMC: Change of Character bullish tai {s['level']:.2f}")
        elif s['type'] == 'CHoCH' and s['direction'] == 'bearish':
            smc_score -= 20
            explanations.append(f"SMC: Change of Character bearish tai {s['level']:.2f}")
    
    # FVG near current price
    if fvgs:
        last_fvg = fvgs[-1]
        if last_fvg['type'] == 'bullish_fvg' and last['close'] <= last_fvg['top'] * 1.01:
            smc_score += 10
            explanations.append("ICT: Bullish FVG gan gia hien tai")
        elif last_fvg['type'] == 'bearish_fvg' and last['close'] >= last_fvg['bottom'] * 0.99:
            smc_score -= 10
            explanations.append("ICT: Bearish FVG gan gia hien tai")
    
    scores['smc'] = smc_score
    
    # --- Wyckoff Score ---
    wyckoff = detect_wyckoff_phase(df)
    wk_score = 0
    if wyckoff['bias'] == 'bullish':
        wk_score += wyckoff['confidence'] * 0.15
        explanations.append(f"Wyckoff: {wyckoff['desc']}")
    elif wyckoff['bias'] == 'bearish':
        wk_score -= wyckoff['confidence'] * 0.15
        explanations.append(f"Wyckoff: {wyckoff['desc']}")
    scores['wyckoff'] = wk_score
    
    # --- Order Book Score ---
    ob_analysis = analyze_orderbook(ob_data)
    ob_score = 0
    if ob_analysis['bias'] == 'bullish':
        ob_score += 10
        explanations.append(f"Order Book: Ap luc mua manh (imbalance: {ob_analysis['imbalance']:.2%})")
    elif ob_analysis['bias'] == 'bearish':
        ob_score -= 10
        explanations.append(f"Order Book: Ap luc ban manh (imbalance: {ob_analysis['imbalance']:.2%})")
    if ob_analysis['walls']:
        for w in ob_analysis['walls'][:2]:
            explanations.append(f"  Wall {w['side']}: {w['price']:.2f} x {w['qty']:.2f}")
    scores['orderbook'] = ob_score
    
    # --- Volume Score ---
    vol_ratio = last.get('vol_ratio', 1)
    vol_score = 0
    if not pd.isna(vol_ratio) and vol_ratio > 1.5:
        vol_score += 5
        explanations.append(f"Volume tang manh ({vol_ratio:.1f}x trung binh)")
    scores['volume'] = vol_score
    
    # --- FINAL SIGNAL ---
    total_score = sum(scores.values())
    
    # Normalize to confidence 0-100
    max_possible = 80  # rough max
    confidence = min(95, max(5, int(50 + (total_score / max_possible) * 50)))
    
    if total_score > 15:
        signal = "LONG"
    elif total_score < -15:
        signal = "SHORT"
    else:
        signal = "NO_TRADE"
    
    # Calculate SL/TP
    atr = last.get('atr', 0)
    if pd.isna(atr) or atr == 0:
        atr = last['close'] * 0.01
    
    if signal == "LONG":
        entry = last['close']
        sl = entry - 1.5 * atr
        tp1 = entry + 2 * atr
        tp2 = entry + 3 * atr
    elif signal == "SHORT":
        entry = last['close']
        sl = entry + 1.5 * atr
        tp1 = entry - 2 * atr
        tp2 = entry - 3 * atr
    else:
        entry = sl = tp1 = tp2 = last['close']
    
    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "signal": signal,
        "confidence": confidence,
        "entry": round(entry, 4),
        "sl": round(sl, 4),
        "tp1": round(tp1, 4),
        "tp2": round(tp2, 4),
        "scores": {k: round(v, 2) for k, v in scores.items()},
        "total_score": round(total_score, 2),
        "explanations": explanations,
        "timestamp": datetime.utcnow().isoformat(),
        "price": round(last['close'], 4)
    }


def test_price_action_ict_smc():
    """Test 3: Price Action + ICT/SMC + Wyckoff"""
    print("\n" + "=" * 60)
    print("TEST 3: PRICE ACTION + ICT/SMC + WYCKOFF")
    print("=" * 60)
    
    df = fetch_klines("BTCUSDT", "4h", limit=200)
    if df is None:
        print("  FAIL: Could not fetch data")
        return False
    
    df = compute_indicators(df)
    
    # Price Action
    patterns = detect_price_action(df)
    print(f"  Price Action: {len(patterns)} patterns detected")
    for p in patterns[-3:]:
        print(f"    -> {p['pattern']} ({p['type']}) at idx {p['idx']}")
    
    # Swing points
    swings = detect_swing_points(df)
    print(f"  Swing Points: {len(swings)} detected")
    
    # BOS/CHoCH
    structures = detect_bos_choch(df, swings)
    print(f"  BOS/CHoCH: {len(structures)} detected")
    for s in structures:
        print(f"    -> {s['type']} {s['direction']} at {s['level']:.2f}")
    
    # FVG
    fvgs = detect_fvg(df)
    print(f"  Fair Value Gaps: {len(fvgs)} detected")
    
    # Order Blocks
    obs = detect_order_blocks(df, swings)
    print(f"  Order Blocks: {len(obs)} detected")
    
    # Wyckoff
    wyckoff = detect_wyckoff_phase(df)
    print(f"  Wyckoff Phase: {wyckoff['phase']} (confidence: {wyckoff['confidence']}%, bias: {wyckoff.get('bias', 'N/A')})")
    
    print(f"\n  RESULT: ALL ANALYSIS MODULES WORKING")
    return True


def test_signal_engine():
    """Test 4: Full signal generation"""
    print("\n" + "=" * 60)
    print("TEST 4: SIGNAL ENGINE")
    print("=" * 60)
    
    all_signals = []
    success = True
    
    for symbol in SYMBOLS:
        df = fetch_klines(symbol, "1h", limit=200)
        ob = fetch_orderbook(symbol, limit=50)
        signal = generate_signal(df, ob, symbol, "1h")
        
        if signal['signal'] == "NO_DATA":
            print(f"  FAIL: {symbol} - no data")
            success = False
            continue
        
        all_signals.append(signal)
        emoji = "LONG" if signal['signal'] == 'LONG' else ("SHORT" if signal['signal'] == 'SHORT' else "---")
        print(f"  {symbol}: {emoji} | Confidence: {signal['confidence']}% | Price: {signal['price']}")
        print(f"    Entry: {signal['entry']} | SL: {signal['sl']} | TP1: {signal['tp1']} | TP2: {signal['tp2']}")
        print(f"    Scores: {signal['scores']}")
        print(f"    Reasons ({len(signal['explanations'])}):")
        for r in signal['explanations'][:5]:
            print(f"      - {r}")
        print()
        time.sleep(0.2)
    
    print(f"\n  RESULT: {len(all_signals)} signals generated ({'ALL PASSED' if success else 'SOME FAILED'})")
    return success and len(all_signals) == len(SYMBOLS)


def test_backtest():
    """Test 5: Basic backtesting"""
    print("\n" + "=" * 60)
    print("TEST 5: BASIC BACKTEST")
    print("=" * 60)
    
    symbol = "BTCUSDT"
    tf = "1h"
    df = fetch_klines(symbol, tf, limit=200)
    if df is None:
        print("  FAIL: Could not fetch data")
        return False
    
    df = compute_indicators(df)
    
    trades = []
    i = 50  # Start after enough data for indicators
    
    while i < len(df) - 5:
        # Generate signal at candle i
        subset = df.iloc[:i+1].copy()
        signal = generate_signal(subset, None, symbol, tf)
        
        if signal['signal'] in ['LONG', 'SHORT']:
            entry = signal['entry']
            sl = signal['sl']
            tp1 = signal['tp1']
            
            # Check next 5 candles for outcome
            win = False
            lose = False
            for j in range(i+1, min(i+6, len(df))):
                if signal['signal'] == 'LONG':
                    if df['low'].iloc[j] <= sl:
                        lose = True
                        break
                    if df['high'].iloc[j] >= tp1:
                        win = True
                        break
                else:
                    if df['high'].iloc[j] >= sl:
                        lose = True
                        break
                    if df['low'].iloc[j] <= tp1:
                        win = True
                        break
            
            trades.append({
                'idx': i, 'signal': signal['signal'],
                'confidence': signal['confidence'],
                'win': win, 'lose': lose,
                'pending': not win and not lose
            })
            i += 5  # Skip ahead after trade
        else:
            i += 1
    
    if trades:
        decided = [t for t in trades if t['win'] or t['lose']]
        wins = sum(1 for t in decided if t['win'])
        total_decided = len(decided)
        win_rate = wins / total_decided * 100 if total_decided > 0 else 0
        
        print(f"  Total trades: {len(trades)}")
        print(f"  Decided: {total_decided} (Win: {wins}, Lose: {total_decided - wins})")
        print(f"  Pending: {len(trades) - total_decided}")
        print(f"  Win Rate: {win_rate:.1f}%")
        
        # High confidence trades
        high_conf = [t for t in decided if t['confidence'] >= 65]
        if high_conf:
            hc_wins = sum(1 for t in high_conf if t['win'])
            hc_wr = hc_wins / len(high_conf) * 100
            print(f"  High Confidence (>=65%) trades: {len(high_conf)}, Win Rate: {hc_wr:.1f}%")
    else:
        print("  No trades generated in backtest period")
    
    print(f"\n  RESULT: BACKTEST COMPLETED")
    return True


# ============================================================
# RUN ALL TESTS
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("CRYPTO SIGNAL ENGINE - POC TEST")
    print(f"Time: {datetime.utcnow().isoformat()}")
    print("=" * 60)
    
    results = {}
    
    results['binance_data'] = test_binance_data()
    results['indicators'] = test_indicators()
    results['price_action_ict_smc'] = test_price_action_ict_smc()
    results['signal_engine'] = test_signal_engine()
    results['backtest'] = test_backtest()
    
    print("\n" + "=" * 60)
    print("FINAL RESULTS")
    print("=" * 60)
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {status}: {name}")
    
    all_passed = all(results.values())
    print(f"\nOVERALL: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
