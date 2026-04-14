import React, { useState, useEffect, useCallback } from 'react';
import { Card } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';
import WinRateKPI from '../components/WinRateKPI';
import { api } from '../lib/api';
import { formatPrice, getSignalBgClass, TIMEFRAME_LABELS } from '../lib/utils';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '../components/ui/table';
import { TrendingUp, TrendingDown, Minus, ChevronLeft, ChevronRight, Filter } from 'lucide-react';

const SYMBOLS = [
  { value: 'all', label: 'Tat ca' },
  { value: 'BTCUSDT', label: 'BTC' },
  { value: 'ETHUSDT', label: 'ETH' },
  { value: 'SOLUSDT', label: 'SOL' },
  { value: 'DOGEUSDT', label: 'DOGE' },
];

const DIRECTIONS = [
  { value: 'all', label: 'Tat ca' },
  { value: 'LONG', label: 'Long' },
  { value: 'SHORT', label: 'Short' },
  { value: 'NO_TRADE', label: 'Khong giao dich' },
];

const TFS = [
  { value: 'all', label: 'Tat ca' },
  { value: '1h', label: '1H' },
  { value: '4h', label: '4H' },
];

export default function HistoryPage() {
  const [signals, setSignals] = useState([]);
  const [winrate, setWinrate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [filters, setFilters] = useState({ symbol: 'all', direction: 'all', tf: 'all' });

  const loadData = useCallback(async () => {
    try {
      setLoading(true);
      const params = { page, limit: 20 };
      if (filters.symbol !== 'all') params.symbol = filters.symbol;
      if (filters.direction !== 'all') params.direction = filters.direction;
      if (filters.tf !== 'all') params.tf = filters.tf;

      const [histData, wrData] = await Promise.all([
        api.signalHistory(params),
        api.winrate(filters.symbol !== 'all' ? filters.symbol : null, filters.tf !== 'all' ? filters.tf : null),
      ]);

      setSignals(histData.signals || []);
      setTotalPages(histData.pages || 1);
      setWinrate(wrData);
    } catch (err) {
      console.error('History load error:', err);
    } finally {
      setLoading(false);
    }
  }, [page, filters]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({ ...prev, [key]: value }));
    setPage(1);
  };

  return (
    <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6" data-testid="history-page">
      <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight mb-6" style={{ fontFamily: 'Space Grotesk' }}>
        Lich su tin hieu
      </h1>

      {/* Win Rate KPI */}
      <div className="mb-6">
        <WinRateKPI data={winrate} />
      </div>

      {/* Filters */}
      <div className="sticky top-14 z-20 bg-background/70 backdrop-blur border-b border-border/50 mb-4 -mx-4 px-4 py-3 sm:-mx-6 sm:px-6 lg:-mx-8 lg:px-8">
        <div className="flex items-center gap-3 flex-wrap">
          <Filter className="w-4 h-4 text-muted-foreground" />
          <Select value={filters.symbol} onValueChange={(v) => handleFilterChange('symbol', v)} data-testid="history-filters-coin-select">
            <SelectTrigger className="w-[110px] h-8 text-xs">
              <SelectValue placeholder="Coin" />
            </SelectTrigger>
            <SelectContent>
              {SYMBOLS.map(s => <SelectItem key={s.value} value={s.value}>{s.label}</SelectItem>)}
            </SelectContent>
          </Select>

          <Select value={filters.direction} onValueChange={(v) => handleFilterChange('direction', v)} data-testid="history-filters-direction-select">
            <SelectTrigger className="w-[130px] h-8 text-xs">
              <SelectValue placeholder="Huong" />
            </SelectTrigger>
            <SelectContent>
              {DIRECTIONS.map(d => <SelectItem key={d.value} value={d.value}>{d.label}</SelectItem>)}
            </SelectContent>
          </Select>

          <Select value={filters.tf} onValueChange={(v) => handleFilterChange('tf', v)} data-testid="history-filters-tf-select">
            <SelectTrigger className="w-[100px] h-8 text-xs">
              <SelectValue placeholder="Khung" />
            </SelectTrigger>
            <SelectContent>
              {TFS.map(t => <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>)}
            </SelectContent>
          </Select>
        </div>
      </div>

      {/* Table */}
      <Card className="border-border/50 bg-card/80">
        {loading ? (
          <div className="p-4 space-y-3">
            {[...Array(5)].map((_, i) => <Skeleton key={i} className="h-10 w-full" />)}
          </div>
        ) : signals.length === 0 ? (
          <div className="text-center py-12 text-muted-foreground">
            Chua co du lieu lich su. Tin hieu se duoc luu tu dong.
          </div>
        ) : (
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead className="text-xs">Thoi gian</TableHead>
                <TableHead className="text-xs">Coin</TableHead>
                <TableHead className="text-xs">Khung</TableHead>
                <TableHead className="text-xs">Tin hieu</TableHead>
                <TableHead className="text-xs text-right">Gia</TableHead>
                <TableHead className="text-xs text-right">Entry</TableHead>
                <TableHead className="text-xs text-right">SL</TableHead>
                <TableHead className="text-xs text-right">TP1</TableHead>
                <TableHead className="text-xs text-center">Do tin cay</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {signals.map((sig, i) => (
                <TableRow key={sig._id || i} className="h-10 hover:bg-white/[0.02]">
                  <TableCell className="text-xs text-muted-foreground font-mono-num">
                    {sig.timestamp ? new Date(sig.timestamp).toLocaleString('vi-VN', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' }) : '---'}
                  </TableCell>
                  <TableCell className="text-xs font-medium">{sig.symbol?.replace('USDT', '')}</TableCell>
                  <TableCell className="text-xs">{TIMEFRAME_LABELS[sig.timeframe] || sig.timeframe}</TableCell>
                  <TableCell>
                    <Badge className={`text-[10px] px-1.5 py-0 ${getSignalBgClass(sig.signal)}`}>
                      {sig.signal === 'LONG' && <TrendingUp className="w-2.5 h-2.5 mr-0.5" />}
                      {sig.signal === 'SHORT' && <TrendingDown className="w-2.5 h-2.5 mr-0.5" />}
                      {sig.signal === 'NO_TRADE' && <Minus className="w-2.5 h-2.5 mr-0.5" />}
                      {sig.signal}
                    </Badge>
                  </TableCell>
                  <TableCell className="text-xs text-right font-mono-num">${formatPrice(sig.price, sig.symbol)}</TableCell>
                  <TableCell className="text-xs text-right font-mono-num">${formatPrice(sig.entry, sig.symbol)}</TableCell>
                  <TableCell className="text-xs text-right font-mono-num text-red-400">${formatPrice(sig.sl, sig.symbol)}</TableCell>
                  <TableCell className="text-xs text-right font-mono-num text-emerald-400">${formatPrice(sig.tp1, sig.symbol)}</TableCell>
                  <TableCell className="text-center">
                    <span className={`font-mono-num text-xs font-semibold ${sig.confidence >= 70 ? 'text-teal-400' : sig.confidence >= 50 ? 'text-sky-400' : 'text-zinc-400'}`}>
                      {sig.confidence}%
                    </span>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex items-center justify-between p-4 border-t border-border/50">
            <span className="text-xs text-muted-foreground">Trang {page}/{totalPages}</span>
            <div className="flex items-center gap-1">
              <Button
                variant="outline"
                size="icon"
                className="h-7 w-7"
                disabled={page <= 1}
                onClick={() => setPage(p => Math.max(1, p - 1))}
                data-testid="history-prev-page"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
              </Button>
              <Button
                variant="outline"
                size="icon"
                className="h-7 w-7"
                disabled={page >= totalPages}
                onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                data-testid="history-next-page"
              >
                <ChevronRight className="w-3.5 h-3.5" />
              </Button>
            </div>
          </div>
        )}
      </Card>
    </div>
  );
}
