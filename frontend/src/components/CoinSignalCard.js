import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Card } from './ui/card';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { TrendingUp, TrendingDown, Minus, ArrowRight } from 'lucide-react';
import { formatPrice, formatChange, getSignalBgClass, getConfidenceBarClass, SYMBOL_COLORS } from '../lib/utils';

export default function CoinSignalCard({ signal }) {
  const navigate = useNavigate();
  if (!signal) return null;

  const { symbol, symbol_name, signal: direction, confidence, price, change_24h, entry, sl, tp1, tp2, timeframe } = signal;
  const color = SYMBOL_COLORS[symbol] || '#888';
  const ticker = symbol.replace('USDT', '');
  const isLong = direction === 'LONG';
  const isShort = direction === 'SHORT';

  return (
    <Card
      className="card-hover cursor-pointer border-border/50 bg-card/80 p-4 relative overflow-hidden group"
      onClick={() => navigate(`/chart/${symbol}`)}
      data-testid="coin-signal-card"
    >
      {/* Subtle glow */}
      <div
        className="absolute top-0 right-0 w-24 h-24 rounded-full opacity-10 blur-2xl"
        style={{ background: color }}
      />

      <div className="relative z-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <div
              className="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold"
              style={{ background: `${color}20`, color: color }}
            >
              {ticker.slice(0, 1)}
            </div>
            <div>
              <div className="font-semibold text-sm" style={{ fontFamily: 'Space Grotesk' }}>{ticker}</div>
              <div className="text-[10px] text-muted-foreground">{symbol_name}</div>
            </div>
          </div>
          <Badge className={`text-[10px] px-2 py-0.5 ${getSignalBgClass(direction)}`} data-testid="coin-signal-direction-badge">
            {isLong && <TrendingUp className="w-3 h-3 mr-1" />}
            {isShort && <TrendingDown className="w-3 h-3 mr-1" />}
            {!isLong && !isShort && <Minus className="w-3 h-3 mr-1" />}
            {direction}
          </Badge>
        </div>

        {/* Price */}
        <div className="mb-3">
          <div className="font-mono-num text-xl font-semibold">
            ${formatPrice(price, symbol)}
          </div>
          <div className={`font-mono-num text-xs ${change_24h >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
            {formatChange(change_24h)}
          </div>
        </div>

        {/* Confidence */}
        <div className="mb-3">
          <div className="flex items-center justify-between mb-1">
            <span className="text-[10px] text-muted-foreground uppercase tracking-wider">Do tin cay</span>
            <span className={`font-mono-num text-sm font-semibold ${confidence >= 70 ? 'text-teal-400' : confidence >= 50 ? 'text-sky-400' : 'text-zinc-400'}`} data-testid="coin-signal-confidence">
              {confidence}%
            </span>
          </div>
          <Progress value={confidence} className={`h-1.5 ${getConfidenceBarClass(confidence)}`} />
        </div>

        {/* Entry / SL / TP */}
        {direction !== 'NO_TRADE' && (
          <div className="grid grid-cols-3 gap-2 text-[10px]">
            <div>
              <span className="text-muted-foreground block">Entry</span>
              <span className="font-mono-num text-foreground">${formatPrice(entry, symbol)}</span>
            </div>
            <div>
              <span className="text-red-400 block">SL</span>
              <span className="font-mono-num text-foreground">${formatPrice(sl, symbol)}</span>
            </div>
            <div>
              <span className="text-emerald-400 block">TP1</span>
              <span className="font-mono-num text-foreground">${formatPrice(tp1, symbol)}</span>
            </div>
          </div>
        )}

        {/* View chart arrow */}
        <div className="flex items-center justify-end mt-2 opacity-0 group-hover:opacity-100 transition-opacity">
          <span className="text-[10px] text-muted-foreground mr-1">Xem bieu do</span>
          <ArrowRight className="w-3 h-3 text-muted-foreground" />
        </div>
      </div>
    </Card>
  );
}
