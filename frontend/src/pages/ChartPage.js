import React, { useState, useEffect, useRef, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { createChart } from 'lightweight-charts';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';
import TimeframeSelector from '../components/TimeframeSelector';
import SignalReasons from '../components/SignalReasons';
import { api } from '../lib/api';
import { formatPrice, formatChange, getSignalBgClass, getConfidenceBarClass, SYMBOL_COLORS } from '../lib/utils';
import { Progress } from '../components/ui/progress';
import { TrendingUp, TrendingDown, Minus, RefreshCw, Target, Shield, Award } from 'lucide-react';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';

const SYMBOLS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'DOGEUSDT'];

export default function ChartPage() {
  const { symbol: paramSymbol } = useParams();
  const navigate = useNavigate();
  const [symbol, setSymbol] = useState(paramSymbol || 'BTCUSDT');
  const [timeframe, setTimeframe] = useState('1h');
  const [signal, setSignal] = useState(null);
  const [orderbook, setOrderbook] = useState(null);
  const [loading, setLoading] = useState(true);
  const [chartLoading, setChartLoading] = useState(true);
  const chartContainerRef = useRef(null);
  const chartRef = useRef(null);
  const candleSeriesRef = useRef(null);
  const volumeSeriesRef = useRef(null);
  const ema9Ref = useRef(null);
  const ema21Ref = useRef(null);

  const loadSignal = useCallback(async () => {
    try {
      setLoading(true);
      const [sigData, obData] = await Promise.all([
        api.liveSignal(symbol, timeframe),
        api.orderbook(symbol, 20),
      ]);
      setSignal(sigData);
      setOrderbook(obData);
    } catch (err) {
      console.error('Signal load error:', err);
    } finally {
      setLoading(false);
    }
  }, [symbol, timeframe]);

  const loadChart = useCallback(async () => {
    if (!chartContainerRef.current) return;
    setChartLoading(true);

    try {
      const [candleData, indicatorData] = await Promise.all([
        api.candles(symbol, timeframe, 300),
        api.indicators(symbol, timeframe),
      ]);

      // Destroy old chart
      if (chartRef.current) {
        chartRef.current.remove();
        chartRef.current = null;
      }

      const chart = createChart(chartContainerRef.current, {
        layout: {
          background: { type: 'solid', color: 'transparent' },
          textColor: 'rgba(255,255,255,0.6)',
          fontFamily: 'IBM Plex Mono, monospace',
          fontSize: 11,
        },
        grid: {
          vertLines: { color: 'rgba(255,255,255,0.04)' },
          horzLines: { color: 'rgba(255,255,255,0.04)' },
        },
        crosshair: {
          mode: 0,
          vertLine: { color: 'rgba(255,255,255,0.15)', width: 1, style: 2 },
          horzLine: { color: 'rgba(255,255,255,0.15)', width: 1, style: 2 },
        },
        rightPriceScale: {
          borderColor: 'rgba(255,255,255,0.08)',
          scaleMargins: { top: 0.1, bottom: 0.2 },
        },
        timeScale: {
          borderColor: 'rgba(255,255,255,0.08)',
          timeVisible: true,
          secondsVisible: false,
        },
        handleScroll: { vertTouchDrag: false },
      });

      // Candlestick series
      const candleSeries = chart.addCandlestickSeries({
        upColor: '#22c55e',
        downColor: '#ef4444',
        borderUpColor: '#22c55e',
        borderDownColor: '#ef4444',
        wickUpColor: 'rgba(255,255,255,0.35)',
        wickDownColor: 'rgba(255,255,255,0.35)',
      });

      if (candleData.candles) {
        candleSeries.setData(candleData.candles);
      }

      // Volume
      const volumeSeries = chart.addHistogramSeries({
        priceFormat: { type: 'volume' },
        priceScaleId: '',
      });
      chart.priceScale('').applyOptions({
        scaleMargins: { top: 0.85, bottom: 0 },
      });
      if (candleData.candles) {
        volumeSeries.setData(
          candleData.candles.map(c => ({
            time: c.time,
            value: c.volume,
            color: c.close >= c.open ? 'rgba(34,197,94,0.2)' : 'rgba(239,68,68,0.2)',
          }))
        );
      }

      // EMA overlays
      if (indicatorData.indicators) {
        const ema9Data = indicatorData.indicators.filter(d => d.ema9).map(d => ({ time: d.time, value: d.ema9 }));
        const ema21Data = indicatorData.indicators.filter(d => d.ema21).map(d => ({ time: d.time, value: d.ema21 }));

        if (ema9Data.length > 0) {
          const ema9Series = chart.addLineSeries({ color: '#2dd4bf', lineWidth: 1, priceLineVisible: false });
          ema9Series.setData(ema9Data);
          ema9Ref.current = ema9Series;
        }
        if (ema21Data.length > 0) {
          const ema21Series = chart.addLineSeries({ color: '#f59e0b', lineWidth: 1, priceLineVisible: false });
          ema21Series.setData(ema21Data);
          ema21Ref.current = ema21Series;
        }
      }

      chart.timeScale().fitContent();
      chartRef.current = chart;
      candleSeriesRef.current = candleSeries;
      volumeSeriesRef.current = volumeSeries;

      // Resize observer
      const ro = new ResizeObserver(() => {
        if (chartContainerRef.current && chartRef.current) {
          chartRef.current.applyOptions({
            width: chartContainerRef.current.clientWidth,
            height: chartContainerRef.current.clientHeight,
          });
        }
      });
      ro.observe(chartContainerRef.current);

    } catch (err) {
      console.error('Chart load error:', err);
    } finally {
      setChartLoading(false);
    }
  }, [symbol, timeframe]);

  useEffect(() => {
    loadSignal();
    loadChart();
    return () => {
      if (chartRef.current) {
        chartRef.current.remove();
        chartRef.current = null;
      }
    };
  }, [symbol, timeframe, loadSignal, loadChart]);

  const handleSymbolChange = (newSymbol) => {
    setSymbol(newSymbol);
    navigate(`/chart/${newSymbol}`, { replace: true });
  };

  const ticker = symbol.replace('USDT', '');
  const color = SYMBOL_COLORS[symbol];

  return (
    <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-4" data-testid="chart-page">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 mb-4">
        <div className="flex items-center gap-3">
          <Select value={symbol} onValueChange={handleSymbolChange}>
            <SelectTrigger className="w-[140px] h-9" data-testid="chart-symbol-selector">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {SYMBOLS.map(s => (
                <SelectItem key={s} value={s}>{s.replace('USDT', '/USDT')}</SelectItem>
              ))}
            </SelectContent>
          </Select>
          {signal && (
            <div>
              <span className="font-mono-num text-xl font-bold">${formatPrice(signal.price, symbol)}</span>
              <span className={`font-mono-num text-sm ml-2 ${(signal.change_24h || 0) >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                {formatChange(signal.change_24h)}
              </span>
            </div>
          )}
        </div>
        <div className="flex items-center gap-2">
          <TimeframeSelector value={timeframe} onChange={setTimeframe} />
          <Button variant="outline" size="icon" className="h-8 w-8" onClick={() => { loadSignal(); loadChart(); }} data-testid="chart-refresh-btn">
            <RefreshCw className="w-3.5 h-3.5" />
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        {/* Chart Area - takes 3 cols */}
        <div className="lg:col-span-3">
          <Card className="border-border/50 bg-card/80 p-2 relative" data-testid="chart-container">
            {chartLoading && (
              <div className="absolute inset-0 flex items-center justify-center z-10 bg-card/60">
                <div className="text-sm text-muted-foreground">Dang tai bieu do...</div>
              </div>
            )}
            <div ref={chartContainerRef} className="w-full" style={{ height: '500px' }} />
            {/* Legend */}
            <div className="flex items-center gap-4 px-2 py-1 text-[10px] text-muted-foreground">
              <span className="flex items-center gap-1">
                <div className="w-3 h-0.5 bg-teal-400" /> EMA 9
              </span>
              <span className="flex items-center gap-1">
                <div className="w-3 h-0.5 bg-amber-400" /> EMA 21
              </span>
            </div>
          </Card>
        </div>

        {/* Signal Detail Panel - 1 col */}
        <div className="space-y-4">
          {/* Signal Badge */}
          {signal && (
            <Card className="border-border/50 bg-card/80 p-4" data-testid="signal-detail-panel">
              <div className="flex items-center justify-between mb-3">
                <Badge className={`text-xs px-3 py-1 ${getSignalBgClass(signal.signal)}`} data-testid="signal-detail-direction">
                  {signal.signal === 'LONG' && <TrendingUp className="w-4 h-4 mr-1" />}
                  {signal.signal === 'SHORT' && <TrendingDown className="w-4 h-4 mr-1" />}
                  {signal.signal === 'NO_TRADE' && <Minus className="w-4 h-4 mr-1" />}
                  {signal.signal}
                </Badge>
                <span className={`font-mono-num text-lg font-bold ${signal.confidence >= 70 ? 'text-teal-400' : signal.confidence >= 50 ? 'text-sky-400' : 'text-zinc-400'}`} data-testid="signal-detail-confidence">
                  {signal.confidence}%
                </span>
              </div>
              <Progress value={signal.confidence} className={`h-1.5 mb-4 ${getConfidenceBarClass(signal.confidence)}`} />

              {signal.signal !== 'NO_TRADE' && (
                <div className="space-y-2">
                  <div className="flex items-center justify-between p-2 rounded bg-secondary/50">
                    <div className="flex items-center gap-1.5">
                      <Target className="w-3.5 h-3.5 text-sky-400" />
                      <span className="text-xs text-muted-foreground">Diem vao</span>
                    </div>
                    <span className="font-mono-num text-sm" data-testid="signal-detail-entry-price">${formatPrice(signal.entry, symbol)}</span>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded bg-secondary/50">
                    <div className="flex items-center gap-1.5">
                      <Shield className="w-3.5 h-3.5 text-red-400" />
                      <span className="text-xs text-muted-foreground">Cat lo (SL)</span>
                    </div>
                    <span className="font-mono-num text-sm text-red-400">${formatPrice(signal.sl, symbol)}</span>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded bg-secondary/50">
                    <div className="flex items-center gap-1.5">
                      <Award className="w-3.5 h-3.5 text-emerald-400" />
                      <span className="text-xs text-muted-foreground">Chot loi (TP1)</span>
                    </div>
                    <span className="font-mono-num text-sm text-emerald-400">${formatPrice(signal.tp1, symbol)}</span>
                  </div>
                  <div className="flex items-center justify-between p-2 rounded bg-secondary/50">
                    <div className="flex items-center gap-1.5">
                      <Award className="w-3.5 h-3.5 text-teal-400" />
                      <span className="text-xs text-muted-foreground">Chot loi (TP2)</span>
                    </div>
                    <span className="font-mono-num text-sm text-teal-400">${formatPrice(signal.tp2, symbol)}</span>
                  </div>
                </div>
              )}
            </Card>
          )}

          {/* Order Book Mini */}
          {orderbook && (
            <Card className="border-border/50 bg-card/80 p-4" data-testid="orderbook-panel">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2" style={{ fontFamily: 'Space Grotesk' }}>
                So lenh
              </h4>
              <div className="flex items-center justify-between mb-2">
                <span className="text-[10px] text-emerald-400">Mua</span>
                <span className="text-[10px] text-muted-foreground">{orderbook.analysis?.bias === 'bullish' ? 'Ap luc mua' : orderbook.analysis?.bias === 'bearish' ? 'Ap luc ban' : 'Can bang'}</span>
                <span className="text-[10px] text-red-400">Ban</span>
              </div>
              <div className="w-full h-2 bg-secondary rounded-full overflow-hidden flex">
                <div
                  className="h-full bg-emerald-500"
                  style={{ width: `${orderbook.analysis ? (orderbook.analysis.bid_vol / (orderbook.analysis.bid_vol + orderbook.analysis.ask_vol)) * 100 : 50}%` }}
                />
                <div className="h-full bg-red-500 flex-1" />
              </div>
              <div className="mt-2 space-y-0.5 max-h-32 overflow-y-auto">
                {orderbook.asks?.slice(0, 5).reverse().map((a, i) => (
                  <div key={`ask-${i}`} className="flex justify-between text-[10px]">
                    <span className="font-mono-num text-red-400">{formatPrice(a[0], symbol)}</span>
                    <span className="font-mono-num text-muted-foreground">{a[1].toFixed(4)}</span>
                  </div>
                ))}
                <div className="border-t border-border/30 my-1" />
                {orderbook.bids?.slice(0, 5).map((b, i) => (
                  <div key={`bid-${i}`} className="flex justify-between text-[10px]">
                    <span className="font-mono-num text-emerald-400">{formatPrice(b[0], symbol)}</span>
                    <span className="font-mono-num text-muted-foreground">{b[1].toFixed(4)}</span>
                  </div>
                ))}
              </div>
            </Card>
          )}

          {/* Signal Reasons */}
          {signal && signal.explanations && (
            <Card className="border-border/50 bg-card/80 p-4">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2" style={{ fontFamily: 'Space Grotesk' }}>
                Ly do tin hieu
              </h4>
              <SignalReasons explanations={signal.explanations} scores={signal.scores} />
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
