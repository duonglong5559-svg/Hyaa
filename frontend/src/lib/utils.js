import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export function formatPrice(price, symbol) {
  if (!price && price !== 0) return '---';
  if (symbol === 'DOGEUSDT') return price.toFixed(5);
  if (symbol === 'SOLUSDT') return price.toFixed(2);
  if (price > 1000) return price.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  if (price > 1) return price.toFixed(4);
  return price.toFixed(6);
}

export function formatChange(change) {
  if (!change && change !== 0) return '0.00%';
  const sign = change >= 0 ? '+' : '';
  return `${sign}${change.toFixed(2)}%`;
}

export function getSignalColor(signal) {
  if (signal === 'LONG') return 'text-emerald-400';
  if (signal === 'SHORT') return 'text-red-400';
  return 'text-zinc-400';
}

export function getSignalBgClass(signal) {
  if (signal === 'LONG') return 'signal-long';
  if (signal === 'SHORT') return 'signal-short';
  return 'signal-neutral';
}

export function getConfidenceColor(confidence) {
  if (confidence >= 80) return 'text-teal-400';
  if (confidence >= 60) return 'text-sky-400';
  return 'text-zinc-400';
}

export function getConfidenceBarClass(confidence) {
  if (confidence >= 80) return '[&>div]:bg-teal-400';
  if (confidence >= 60) return '[&>div]:bg-sky-400';
  return '[&>div]:bg-zinc-500';
}

export const SYMBOL_COLORS = {
  BTCUSDT: '#F7931A',
  ETHUSDT: '#627EEA',
  SOLUSDT: '#9945FF',
  DOGEUSDT: '#C2A633',
};

export const TIMEFRAME_LABELS = {
  '5m': 'M5', '15m': 'M15', '30m': 'M30',
  '1h': '1H', '4h': '4H', '12h': '12H', '1d': '1D'
};
