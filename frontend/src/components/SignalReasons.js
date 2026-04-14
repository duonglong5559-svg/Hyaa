import React from 'react';
import { Card } from './ui/card';
import { Badge } from './ui/badge';
import { BarChart3, BookOpen, Brain, Layers, TrendingUp } from 'lucide-react';

const CATEGORIES = [
  { key: 'ta', label: 'Chi bao ky thuat', icon: BarChart3, keywords: ['RSI', 'MACD', 'EMA', 'Bollinger'] },
  { key: 'price_action', label: 'Price Action', icon: TrendingUp, keywords: ['Price Action', 'engulfing', 'hammer', 'doji', 'pin_bar', 'shooting'] },
  { key: 'smc', label: 'ICT / SMC', icon: Layers, keywords: ['BOS', 'CHoCH', 'FVG', 'Order Block'] },
  { key: 'wyckoff', label: 'Wyckoff', icon: Brain, keywords: ['Wyckoff'] },
  { key: 'orderbook', label: 'Order Book', icon: BookOpen, keywords: ['Order Book', 'Ap luc'] },
];

export default function SignalReasons({ explanations = [], scores = {} }) {
  const categorized = CATEGORIES.map(cat => {
    const reasons = explanations.filter(e =>
      cat.keywords.some(k => e.toLowerCase().includes(k.toLowerCase()))
    );
    return { ...cat, reasons, score: scores[cat.key] || 0 };
  });

  const uncategorized = explanations.filter(e =>
    !CATEGORIES.some(cat => cat.keywords.some(k => e.toLowerCase().includes(k.toLowerCase())))
  );

  return (
    <div className="space-y-2" data-testid="signal-reasons">
      {categorized.filter(c => c.reasons.length > 0).map(cat => {
        const Icon = cat.icon;
        return (
          <div key={cat.key} className="rounded-lg border border-border/50 bg-secondary/30 p-3">
            <div className="flex items-center justify-between mb-1.5">
              <div className="flex items-center gap-1.5">
                <Icon className="w-3.5 h-3.5 text-muted-foreground" />
                <span className="text-xs font-medium">{cat.label}</span>
              </div>
              <Badge
                variant="outline"
                className={`text-[10px] px-1.5 py-0 ${
                  cat.score > 0 ? 'border-emerald-500/30 text-emerald-400' :
                  cat.score < 0 ? 'border-red-500/30 text-red-400' :
                  'border-zinc-500/30 text-zinc-400'
                }`}
              >
                {cat.score > 0 ? '+' : ''}{cat.score}
              </Badge>
            </div>
            <ul className="space-y-0.5">
              {cat.reasons.map((r, i) => (
                <li key={i} className="text-[11px] text-muted-foreground pl-5">
                  {r}
                </li>
              ))}
            </ul>
          </div>
        );
      })}

      {uncategorized.length > 0 && (
        <div className="rounded-lg border border-border/50 bg-secondary/30 p-3">
          <div className="text-xs font-medium mb-1.5">Khac</div>
          <ul className="space-y-0.5">
            {uncategorized.map((r, i) => (
              <li key={i} className="text-[11px] text-muted-foreground pl-2">{r}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
