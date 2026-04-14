import React, { useState, useEffect, useCallback } from 'react';
import { toast } from 'sonner';
import CoinSignalCard from '../components/CoinSignalCard';
import WinRateKPI from '../components/WinRateKPI';
import SignalReasons from '../components/SignalReasons';
import { Card } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { RefreshCw, Clock, TrendingUp, TrendingDown, Minus } from 'lucide-react';
import { api } from '../lib/api';
import { formatPrice, getSignalBgClass } from '../lib/utils';

export default function Dashboard() {
  const [signals, setSignals] = useState([]);
  const [winrate, setWinrate] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [lastUpdate, setLastUpdate] = useState(null);

  const loadData = useCallback(async (showToast = false) => {
    try {
      const [dashData, wrData] = await Promise.all([
        api.dashboard(),
        api.winrate()
      ]);
      setSignals(dashData.signals || []);
      setWinrate(wrData);
      setLastUpdate(new Date());
      if (showToast) toast.success('Du lieu da duoc cap nhat');
    } catch (err) {
      console.error('Dashboard load error:', err);
      toast.error('Khong the tai du lieu');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadData();
    const interval = setInterval(() => loadData(), 60000);
    return () => clearInterval(interval);
  }, [loadData]);

  const handleRefresh = () => {
    setRefreshing(true);
    loadData(true);
  };

  // Get recent signal feed from all signals
  const signalFeed = signals
    .filter(s => s.signal !== 'NO_TRADE')
    .sort((a, b) => (b.confidence || 0) - (a.confidence || 0));

  if (loading) {
    return (
      <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
          {[...Array(4)].map((_, i) => (
            <Card key={i} className="p-4 border-border/50 bg-card/80">
              <Skeleton className="h-8 w-20 mb-3" />
              <Skeleton className="h-6 w-32 mb-2" />
              <Skeleton className="h-4 w-full mb-2" />
              <Skeleton className="h-3 w-full" />
            </Card>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6" data-testid="dashboard-page">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight" style={{ fontFamily: 'Space Grotesk' }}>
            Tong quan thi truong
          </h1>
          <p className="text-sm text-muted-foreground mt-1">
            Tin hieu giao dich realtime cho BTC, ETH, SOL, DOGE
          </p>
        </div>
        <div className="flex items-center gap-3">
          {lastUpdate && (
            <div className="flex items-center gap-1 text-[10px] text-muted-foreground">
              <Clock className="w-3 h-3" />
              {lastUpdate.toLocaleTimeString('vi-VN')}
            </div>
          )}
          <Button
            variant="outline"
            size="sm"
            onClick={handleRefresh}
            disabled={refreshing}
            className="gap-1.5"
            data-testid="dashboard-refresh-btn"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${refreshing ? 'animate-spin' : ''}`} />
            <span className="hidden sm:inline">Lam moi</span>
          </Button>
        </div>
      </div>

      {/* Coin Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4 mb-6">
        {signals.map(sig => (
          <CoinSignalCard key={sig.symbol} signal={sig} />
        ))}
      </div>

      {/* Bottom Row: Signal Feed + Win Rate */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Signal Feed */}
        <div className="lg:col-span-2">
          <Card className="border-border/50 bg-card/80 p-4">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-3"
                style={{ fontFamily: 'Space Grotesk' }}>
              Tin hieu moi nhat
            </h3>
            
            {signalFeed.length === 0 ? (
              <div className="text-center py-8 text-sm text-muted-foreground">
                Chua co tin hieu giao dich
              </div>
            ) : (
              <div className="space-y-2">
                {signalFeed.map((sig, i) => (
                  <div key={`${sig.symbol}-${i}`} className="flex items-center justify-between p-3 rounded-lg bg-secondary/30 border border-border/30">
                    <div className="flex items-center gap-3">
                      <Badge className={`text-[10px] px-2 py-0.5 ${getSignalBgClass(sig.signal)}`}>
                        {sig.signal === 'LONG' && <TrendingUp className="w-3 h-3 mr-1" />}
                        {sig.signal === 'SHORT' && <TrendingDown className="w-3 h-3 mr-1" />}
                        {sig.signal === 'NO_TRADE' && <Minus className="w-3 h-3 mr-1" />}
                        {sig.signal}
                      </Badge>
                      <div>
                        <span className="font-medium text-sm">{sig.symbol.replace('USDT', '')}</span>
                        <span className="text-muted-foreground text-xs ml-2">{sig.timeframe}</span>
                      </div>
                    </div>
                    <div className="flex items-center gap-4">
                      <div className="text-right">
                        <div className="font-mono-num text-sm">${formatPrice(sig.price, sig.symbol)}</div>
                        <div className="text-[10px] text-muted-foreground">Entry: ${formatPrice(sig.entry, sig.symbol)}</div>
                      </div>
                      <div className={`font-mono-num text-sm font-semibold ${sig.confidence >= 70 ? 'text-teal-400' : sig.confidence >= 50 ? 'text-sky-400' : 'text-zinc-400'}`}>
                        {sig.confidence}%
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Signal details for best signal */}
            {signalFeed.length > 0 && (
              <div className="mt-4">
                <h4 className="text-xs font-medium text-muted-foreground mb-2">Phan tich chi tiet - {signalFeed[0].symbol.replace('USDT', '')}</h4>
                <SignalReasons
                  explanations={signalFeed[0].explanations || []}
                  scores={signalFeed[0].scores || {}}
                />
              </div>
            )}
          </Card>
        </div>

        {/* Win Rate */}
        <div>
          <WinRateKPI data={winrate} />
          
          {/* Market Sentiment mini */}
          <Card className="border-border/50 bg-card/80 p-4 mt-4">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-3"
                style={{ fontFamily: 'Space Grotesk' }}>
              Cam xuc thi truong
            </h3>
            <div className="space-y-2">
              {signals.map(sig => {
                const obBias = sig.orderbook?.bias || 'neutral';
                const imbalance = sig.orderbook?.imbalance || 0;
                return (
                  <div key={sig.symbol} className="flex items-center justify-between">
                    <span className="text-xs font-medium">{sig.symbol?.replace('USDT', '')}</span>
                    <div className="flex items-center gap-2">
                      <div className="w-20 h-1.5 bg-secondary rounded-full overflow-hidden">
                        <div
                          className={`h-full rounded-full ${imbalance > 0 ? 'bg-emerald-400' : imbalance < 0 ? 'bg-red-400' : 'bg-zinc-500'}`}
                          style={{ width: `${Math.min(100, Math.abs(imbalance) * 100 + 50)}%` }}
                        />
                      </div>
                      <span className={`text-[10px] font-mono-num ${obBias === 'bullish' ? 'text-emerald-400' : obBias === 'bearish' ? 'text-red-400' : 'text-zinc-400'}`}>
                        {obBias === 'bullish' ? 'Mua' : obBias === 'bearish' ? 'Ban' : 'Trung tinh'}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
