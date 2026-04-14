import React from 'react';
import { ToggleGroup, ToggleGroupItem } from './ui/toggle-group';
import { TIMEFRAME_LABELS } from '../lib/utils';

const TIMEFRAMES = ['5m', '15m', '30m', '1h', '4h', '12h', '1d'];

export default function TimeframeSelector({ value, onChange }) {
  return (
    <ToggleGroup
      type="single"
      value={value}
      onValueChange={(v) => v && onChange(v)}
      className="bg-secondary/50 rounded-lg p-0.5"
      data-testid="timeframe-selector"
    >
      {TIMEFRAMES.map(tf => (
        <ToggleGroupItem
          key={tf}
          value={tf}
          className="text-[11px] font-medium px-2.5 py-1 h-7 data-[state=on]:bg-primary data-[state=on]:text-primary-foreground"
          data-testid={`timeframe-option-${tf}`}
        >
          {TIMEFRAME_LABELS[tf]}
        </ToggleGroupItem>
      ))}
    </ToggleGroup>
  );
}
