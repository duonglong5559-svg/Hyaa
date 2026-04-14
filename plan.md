# plan.md

## 1) Objectives
- Xây dựng web app (tiếng Việt) phát tín hiệu entry cho **BTC/ETH/SOL/DOGE** dựa trên **Binance API**.
- Core flow: **Market data (klines + order book) → phân tích (TA + order flow + price action/ICT/SMC/Wyckoff) → signal + confidence → lưu lịch sử → theo dõi win rate → realtime push → hiển thị chart đa khung**.
- MVP tập trung chứng minh pipeline hoạt động end-to-end; mục tiêu “80% win rate” được xử lý như **đo lường/hiệu chỉnh** (không cam kết ngay từ v1).

## 2) Implementation Steps (Phased)

### Phase 1 — Core POC (Isolation: data → features → signal → backtest/score) 
**User stories**
1. Là người dùng, tôi muốn chọn coin + timeframe để xem tín hiệu mới nhất và mức confidence.
2. Là người dùng, tôi muốn hệ thống lấy được nến và order book từ Binance ổn định (retry/rate limit).
3. Là người dùng, tôi muốn xem vì sao có tín hiệu (các điều kiện nào đang đúng).
4. Là người dùng, tôi muốn backtest nhanh trên dữ liệu lịch sử để ước lượng win rate theo từng coin/timeframe.
5. Là người dùng, tôi muốn cấu hình rule/weights để tinh chỉnh confidence.

**Steps**
- Web research ngắn: best practices Binance public endpoints, rate limits, WS streams; lightweight-charts integration notes.
- Viết **script Python POC** (không UI):
  - Fetch klines cho {BTC,ETH,SOL,DOGE} trên {5m,15m,30m,1h,4h,12h,1d}.
  - Fetch order book depth (snapshot) + (tuỳ) mini-ticker/aggTrades để proxy sentiment/flow.
  - Compute indicators: RSI, MACD, Bollinger Bands, EMA (multi periods).
  - Feature extraction MVP cho:
    - Order book imbalance + wall detection (top N levels).
    - Price action: swing high/low, engulfing/doji/hammer (tối thiểu 3–5 mẫu).
    - ICT/SMC MVP: BOS/CHoCH bằng swing breaks; liquidity sweep (fakeout) đơn giản; FVG phát hiện gap 3-candle.
    - Wyckoff MVP: heuristic accumulation/distribution dựa trên range + volume expansion.
  - Rule engine → **signal LONG/SHORT/NO-TRADE** + confidence (0–100) + explanations.
  - Backtest đơn giản: entry at close, exit by fixed RR/SL hoặc time-based; report win rate.
- “Fix until it works”: ổn định fetch, tính chỉ báo, không lỗi timeframe, output JSON chuẩn.
- Deliverable: 1 bộ JSON mẫu/coin/timeframe + báo cáo backtest để chốt rule MVP.

### Phase 2 — V1 App Development (FastAPI + React + MongoDB) 
**User stories**
1. Là người dùng, tôi muốn dashboard thấy 4 coin và tín hiệu hiện tại theo timeframe.
2. Là người dùng, tôi muốn mở chart nến realtime và đổi timeframe (m5→1d) mượt.
3. Là người dùng, tôi muốn click 1 tín hiệu để xem chi tiết: entry/SL/TP gợi ý + lý do.
4. Là người dùng, tôi muốn xem lịch sử tín hiệu và trạng thái win/lose/pending.
5. Là người dùng, tôi muốn bật thông báo realtime khi có tín hiệu mới.

**Backend (FastAPI)**
- Modules: `binance_client`, `indicators`, `features`, `signal_engine`, `backtest`, `notifier`, `storage`.
- API endpoints MVP:
  - `GET /markets` (coins/timeframes)
  - `GET /candles?symbol=&tf=&limit=`
  - `GET /orderbook?symbol=&limit=`
  - `GET /signals/latest?symbol=&tf=`
  - `GET /signals/history?symbol=&tf=&from=&to=`
  - `POST /signals/recompute` (admin/dev)
- Scheduler/worker: poll mỗi N giây/phút theo timeframe để tạo signal mới; lưu Mongo.
- Realtime: WebSocket `WS /ws/signals` push khi có signal mới.

**Database (MongoDB)**
- Collections: `signals`, `signal_runs` (debug), `outcomes` (win/lose), `configs` (weights/rules).
- Outcome evaluation job: khi đủ điều kiện exit → cập nhật win/lose; tính win rate theo coin/tf.

**Frontend (React)**
- Pages:
  - Dashboard (cards 4 coin, timeframe selector, latest signal + confidence)
  - Chart page (lightweight-charts candlestick + overlays cơ bản)
  - History page (table + filters + win rate)
  - Settings (weights/rules basic)
- Realtime: subscribe WS, toast/notification panel.
- i18n: hardcode Vietnamese v1 (chưa cần framework i18n).

**End-of-phase testing**
- 1 vòng E2E: data fetch → signal generated → saved → displayed → WS push → history/outcome updates.

### Phase 3 — Feature Expansion + Hardening
**User stories**
1. Là người dùng, tôi muốn xem overlay vùng SMC/Order Block/FVG trên chart.
2. Là người dùng, tôi muốn cấu hình risk model (RR, SL rule) theo coin/timeframe.
3. Là người dùng, tôi muốn so sánh win rate theo strategy version và timeframe.
4. Là người dùng, tôi muốn nhận thông báo qua Telegram/Email (tuỳ chọn).
5. Là người dùng, tôi muốn hệ thống chạy ổn định khi tăng số symbol/timeframe.

**Steps**
- Nâng cấp order flow: incremental depth/aggTrades (nếu khả thi) + better imbalance metrics.
- Chuẩn hoá “strategy versioning”: lưu config snapshot mỗi run.
- Chart overlays: zones + markers entry/exit + annotations.
- Notifications: thêm channel (Telegram) + rate limiting.
- Observability: logs, metrics cơ bản, healthcheck.
- Testing: thêm unit tests cho feature detectors + regression tests cho signal engine.

### Phase 4 — Optional: Auth + Multi-user (chỉ làm khi bạn xác nhận)
**User stories**
1. Là người dùng, tôi muốn đăng nhập để lưu cấu hình và watchlist.
2. Là người dùng, tôi muốn nhận thông báo theo cấu hình cá nhân.
3. Là người dùng, tôi muốn chia sẻ link tín hiệu.
4. Là người dùng, tôi muốn phân quyền admin để chỉnh rules.
5. Là người dùng, tôi muốn audit thay đổi cấu hình.

## 3) Next Actions (Immediate)
1. Chốt MVP cho backtest/outcome: cách vào lệnh/thoát lệnh (RR/SL/time-based) để đo win rate nhất quán.
2. Thực hiện Phase 1 POC script: fetch klines+depth cho 4 coin và 7 timeframe; xuất JSON + report.
3. Chốt rule/weights v1 dựa trên report; xác định ngưỡng confidence để phát “entry”.
4. Dựng FastAPI skeleton + Mongo models + 1 endpoint `/signals/latest` dùng engine POC.

## 4) Success Criteria
- POC chạy ổn định, tạo được signal + confidence + explanations cho mọi {coin,timeframe} và backtest ra report.
- V1 app: dashboard + chart đa timeframe hoạt động, có WS notification, có lịch sử tín hiệu và win rate tính được.
- Không crash khi Binance chậm/rate-limit (retry + graceful errors).
- Win rate được **đo lường và hiển thị minh bạch** theo coin/timeframe/strategy version; có khả năng tinh chỉnh để cải thiện dần hướng tới mục tiêu 80%.