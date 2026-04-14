import React from 'react';
import { Card } from './ui/card';
import { Progress } from './ui/progress';
import { Trophy, TrendingUp, TrendingDown, BarChart3 } from 'lucide-react';
import { getConfidenceBarClass } from '../lib/utils';

export default function WinRateKPI({ data }) {
  if (!data) return null;

  const { total_signals, win_rate, wins, losses, pending } = data;

  const stats = [
    { label: 'Ty le thang', value: `${win_rate}%`, icon: Trophy, color: 'text-teal-400' },
    { label: 'Thang', value: wins, icon: TrendingUp, color: 'text-emerald-400' },
    { label: 'Thua', value: losses, icon: TrendingDown, color: 'text-red-400' },
    { label: 'Tong tin hieu', value: total_signals, icon: BarChart3, color: 'text-sky-400' },
  ];

  return (
    <Card className="border-border/50 bg-card/80 p-4" data-testid="winrate-kpi">
      <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-3"
          style={{ fontFamily: 'Space Grotesk' }}>
        Hieu suat giao dich
      </h3>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        {stats.map(s => {
          const Icon = s.icon;
          return (
            <div key={s.label} className="text-center">
              <Icon className={`w-4 h-4 mx-auto mb-1 ${s.color}`} />
              <div className="font-mono-num text-lg font-bold">{s.value}</div>
              <div className="text-[10px] text-muted-foreground">{s.label}</div>
            </div>
          );
        })}
      </div>

      <div className="mt-3">
        <Progress value={win_rate} className={`h-2 ${getConfidenceBarClass(win_rate)}`} />
      </div>
    </Card>
  );
}
