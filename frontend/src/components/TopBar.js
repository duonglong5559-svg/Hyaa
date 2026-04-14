import React, { useState, useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { BarChart3, LineChart, History, Bell, BellOff, Activity } from 'lucide-react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { cn } from '../lib/utils';

const NAV_ITEMS = [
  { path: '/', label: 'Tong quan', icon: BarChart3 },
  { path: '/chart', label: 'Bieu do', icon: LineChart },
  { path: '/history', label: 'Lich su', icon: History },
];

export default function TopBar() {
  const location = useLocation();
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [isLive, setIsLive] = useState(true);

  useEffect(() => {
    const interval = setInterval(() => setIsLive(prev => prev), 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <header className="sticky top-0 z-50 border-b border-border/50 bg-background/80 backdrop-blur-xl" data-testid="topbar">
      <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2.5" data-testid="topbar-logo">
            <Activity className="w-6 h-6 text-teal-400" />
            <span className="text-lg font-semibold tracking-tight" style={{ fontFamily: 'Space Grotesk' }}>
              CryptoSignal
            </span>
            <Badge variant="outline" className="text-[10px] px-1.5 py-0 border-teal-500/30 text-teal-400 hidden sm:inline-flex">
              PRO
            </Badge>
          </Link>

          {/* Nav */}
          <nav className="flex items-center gap-1">
            {NAV_ITEMS.map(item => {
              const Icon = item.icon;
              const isActive = location.pathname === item.path || 
                (item.path === '/chart' && location.pathname.startsWith('/chart'));
              return (
                <Link key={item.path} to={item.path}>
                  <Button
                    variant={isActive ? 'secondary' : 'ghost'}
                    size="sm"
                    className={cn(
                      'gap-1.5 text-xs font-medium',
                      isActive && 'bg-secondary text-foreground'
                    )}
                    data-testid={`nav-${item.label.toLowerCase().replace(/\s/g, '-')}`}
                  >
                    <Icon className="w-3.5 h-3.5" />
                    <span className="hidden sm:inline">{item.label}</span>
                  </Button>
                </Link>
              );
            })}
          </nav>

          {/* Right side */}
          <div className="flex items-center gap-2">
            {/* Live indicator */}
            <div className="flex items-center gap-1.5 px-2 py-1 rounded-full bg-secondary/50" data-testid="topbar-market-status">
              <div className={cn('w-1.5 h-1.5 rounded-full', isLive ? 'bg-emerald-400 animate-pulse-live' : 'bg-zinc-500')} />
              <span className="text-[10px] font-medium text-muted-foreground">
                {isLive ? 'LIVE' : 'OFFLINE'}
              </span>
            </div>

            {/* Notifications */}
            <Button
              variant="ghost"
              size="icon"
              className="h-8 w-8"
              onClick={() => setNotificationsEnabled(!notificationsEnabled)}
              data-testid="topbar-notifications-button"
            >
              {notificationsEnabled ? (
                <Bell className="w-4 h-4 text-teal-400" />
              ) : (
                <BellOff className="w-4 h-4 text-muted-foreground" />
              )}
            </Button>
          </div>
        </div>
      </div>
    </header>
  );
}
