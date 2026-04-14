{
  "app_context": {
    "app_type": "dashboard",
    "language": "vi-VN",
    "audience": "Vietnamese crypto traders needing fast, actionable signals",
    "brand_attributes": [
      "chuyên nghiệp",
      "đáng tin cậy",
      "tốc độ cao",
      "data-dense nhưng dễ quét",
      "kỷ luật giao dịch"
    ],
    "north_star_actions": [
      "Xem tín hiệu mới nhất cho BTC/ETH/SOL/DOGE",
      "Mở biểu đồ nến + đổi timeframe",
      "Đọc lý do tín hiệu (RSI/MACD/BB/EMA + Orderbook + Sentiment + ICT/SMC/Wyckoff)",
      "Bật thông báo realtime",
      "Theo dõi lịch sử + win rate"
    ]
  },

  "visual_personality": {
    "style_fusion": [
      "Institutional trading terminal density (Bloomberg-like information hierarchy)",
      "Modern crypto dashboard cards (Dribbble/Behance modular tiles)",
      "Subtle ‘neon edge’ accents (teal/cyan) without heavy gradients",
      "Bento-grid layout + resizable panels for chart page"
    ],
    "do_not": [
      "No playful gradients, no purple/pink gradients",
      "No centered single-column marketing layout",
      "No glossy skeuomorphic effects",
      "Avoid large gradient backgrounds >20% viewport"
    ]
  },

  "typography": {
    "font_pairing": {
      "display": {
        "name": "Space Grotesk",
        "usage": "Page titles, section headers, coin tickers",
        "fallback": "ui-sans-serif, system-ui"
      },
      "body": {
        "name": "Manrope",
        "usage": "Body text, labels, Vietnamese diacritics, UI copy",
        "fallback": "ui-sans-serif, system-ui"
      },
      "numbers_optional": {
        "name": "IBM Plex Mono",
        "usage": "Prices, % changes, SL/TP values (optional for precision)",
        "fallback": "ui-monospace, SFMono-Regular"
      }
    },
    "text_size_hierarchy": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight",
      "h2": "text-base md:text-lg font-medium text-muted-foreground",
      "section_title": "text-sm font-semibold tracking-wide uppercase",
      "body": "text-sm md:text-base",
      "small": "text-xs text-muted-foreground"
    },
    "numeric_formatting": {
      "rule": "Always use tabular numbers for price/percent columns",
      "tailwind": "[font-variant-numeric:tabular-nums]"
    }
  },

  "color_system": {
    "mode": "dark-first",
    "semantic_rules": {
      "long": "green/emerald",
      "short": "red",
      "no_trade": "neutral/zinc",
      "confidence": "teal/cyan scale",
      "warning": "amber"
    },
    "tokens_css_custom_properties": {
      "note": "Implement by overriding :root and .dark in /app/frontend/src/index.css. Keep HSL tokens compatible with shadcn.",
      "dark": {
        "--background": "222 22% 6%",
        "--foreground": "210 20% 96%",
        "--card": "222 22% 8%",
        "--card-foreground": "210 20% 96%",
        "--popover": "222 22% 8%",
        "--popover-foreground": "210 20% 96%",

        "--primary": "174 72% 44%",
        "--primary-foreground": "222 22% 8%",

        "--secondary": "222 18% 14%",
        "--secondary-foreground": "210 20% 96%",

        "--muted": "222 16% 14%",
        "--muted-foreground": "215 14% 70%",

        "--accent": "222 18% 14%",
        "--accent-foreground": "210 20% 96%",

        "--destructive": "0 72% 52%",
        "--destructive-foreground": "210 20% 96%",

        "--border": "222 14% 18%",
        "--input": "222 14% 18%",
        "--ring": "174 72% 44%",

        "--radius": "0.75rem",

        "--chart-1": "174 72% 44%",
        "--chart-2": "142 70% 45%",
        "--chart-3": "0 72% 52%",
        "--chart-4": "38 92% 55%",
        "--chart-5": "215 18% 65%"
      },
      "extra_design_tokens": {
        "--surface-1": "#0b0f14",
        "--surface-2": "#0f1620",
        "--surface-3": "#121b26",
        "--stroke-soft": "rgba(255,255,255,0.06)",
        "--stroke-strong": "rgba(255,255,255,0.12)",
        "--glow-teal": "rgba(45, 212, 191, 0.18)",
        "--glow-red": "rgba(239, 68, 68, 0.16)",
        "--shadow-elev-1": "0 10px 30px rgba(0,0,0,0.35)",
        "--shadow-elev-2": "0 18px 60px rgba(0,0,0,0.45)",
        "--noise-opacity": "0.06"
      }
    },
    "component_color_usage": {
      "app_background": "Solid near-black with subtle noise overlay; no large gradients.",
      "cards": "Use --card with 1px border --stroke-soft; hover border becomes --stroke-strong.",
      "positive": "Emerald for LONG + profit metrics",
      "negative": "Red for SHORT + loss metrics",
      "neutral": "Zinc/Slate for NO_TRADE"
    },
    "allowed_gradients": {
      "rule": "Only decorative overlays; max 20% viewport; never on text-heavy areas.",
      "examples": [
        "radial-gradient(600px circle at 20% 10%, rgba(45,212,191,0.10), transparent 55%)",
        "radial-gradient(500px circle at 80% 0%, rgba(56,189,248,0.08), transparent 60%)"
      ]
    }
  },

  "layout_and_grid": {
    "global": {
      "max_width": "1440px content cap for large screens; allow full-bleed chart area",
      "page_padding": "px-4 sm:px-6 lg:px-8",
      "vertical_rhythm": "space-y-6 on pages; cards use gap-4",
      "mobile_first": "Single column -> 2 columns -> 12-col grid"
    },
    "dashboard_page": {
      "structure": [
        "Top bar: app name + market status + notification bell + settings",
        "Row 1: 4 coin signal cards (responsive grid)",
        "Row 2: Signal feed (left) + Win rate summary (right)",
        "Row 3: Market sentiment + volatility/ATR mini charts"
      ],
      "grid": "grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4"
    },
    "chart_page": {
      "structure": [
        "Left: Chart (dominant)",
        "Right: Signal detail + reasons + orderbook snapshot",
        "Bottom (collapsible on mobile): signal history mini table"
      ],
      "implementation": "Use shadcn Resizable panels on desktop; on mobile switch to Tabs (Biểu đồ / Phân tích / Lịch sử)."
    },
    "history_page": {
      "structure": [
        "Filters bar (coin, direction, timeframe, date range)",
        "Win rate KPI strip",
        "Table with pagination"
      ]
    }
  },

  "components": {
    "component_path": {
      "navigation": [
        "/app/frontend/src/components/ui/navigation-menu.jsx",
        "/app/frontend/src/components/ui/sheet.jsx",
        "/app/frontend/src/components/ui/breadcrumb.jsx"
      ],
      "cards_and_kpis": [
        "/app/frontend/src/components/ui/card.jsx",
        "/app/frontend/src/components/ui/badge.jsx",
        "/app/frontend/src/components/ui/progress.jsx",
        "/app/frontend/src/components/ui/separator.jsx",
        "/app/frontend/src/components/ui/skeleton.jsx"
      ],
      "filters_forms": [
        "/app/frontend/src/components/ui/select.jsx",
        "/app/frontend/src/components/ui/input.jsx",
        "/app/frontend/src/components/ui/calendar.jsx",
        "/app/frontend/src/components/ui/popover.jsx",
        "/app/frontend/src/components/ui/checkbox.jsx",
        "/app/frontend/src/components/ui/switch.jsx"
      ],
      "tables": [
        "/app/frontend/src/components/ui/table.jsx",
        "/app/frontend/src/components/ui/pagination.jsx"
      ],
      "overlays": [
        "/app/frontend/src/components/ui/dialog.jsx",
        "/app/frontend/src/components/ui/drawer.jsx",
        "/app/frontend/src/components/ui/tooltip.jsx",
        "/app/frontend/src/components/ui/hover-card.jsx"
      ],
      "tabs_timeframes": [
        "/app/frontend/src/components/ui/tabs.jsx",
        "/app/frontend/src/components/ui/toggle-group.jsx",
        "/app/frontend/src/components/ui/toggle.jsx"
      ],
      "notifications": [
        "/app/frontend/src/components/ui/sonner.jsx"
      ],
      "layout_power": [
        "/app/frontend/src/components/ui/resizable.jsx",
        "/app/frontend/src/components/ui/scroll-area.jsx"
      ]
    },
    "custom_components_to_build": {
      "note": "Create as React .js components (not .tsx).",
      "list": [
        {
          "name": "TopBar",
          "purpose": "Global nav + market status + notification bell",
          "data_testids": [
            "topbar-market-status",
            "topbar-notifications-button",
            "topbar-settings-button"
          ]
        },
        {
          "name": "CoinSignalCard",
          "purpose": "BTC/ETH/SOL/DOGE tile with direction badge, confidence, entry/SL/TP",
          "data_testids": [
            "coin-signal-card",
            "coin-signal-direction-badge",
            "coin-signal-confidence"
          ]
        },
        {
          "name": "TimeframeSelector",
          "purpose": "M5..1D toggle group",
          "data_testids": [
            "timeframe-selector",
            "timeframe-option-m5",
            "timeframe-option-1d"
          ]
        },
        {
          "name": "SignalReasons",
          "purpose": "Structured reasons list grouped by: Indicators / Orderbook / Sentiment / ICT-SMC / Wyckoff",
          "data_testids": [
            "signal-reasons"
          ]
        },
        {
          "name": "WinRateKPI",
          "purpose": "Win rate, total signals, streak, last 7d",
          "data_testids": [
            "winrate-kpi"
          ]
        },
        {
          "name": "RealtimeToasts",
          "purpose": "Sonner toast wrapper for new signals",
          "data_testids": [
            "realtime-toast"
          ]
        }
      ]
    }
  },

  "charts_and_data_viz": {
    "primary_chart": {
      "library": "TradingView Lightweight Charts",
      "theme_guidance": {
        "background": "transparent (let card surface show)",
        "grid": "rgba(255,255,255,0.06)",
        "crosshair": "rgba(255,255,255,0.18)",
        "up_candle": "#22c55e",
        "down_candle": "#ef4444",
        "wick": "rgba(255,255,255,0.35)",
        "ema": "#2dd4bf",
        "bbands": "rgba(56,189,248,0.55)",
        "volume": "rgba(148,163,184,0.35)"
      },
      "performance": [
        "Use requestAnimationFrame batching for realtime updates",
        "Avoid re-creating chart instance on timeframe change; update series data",
        "Use ResizeObserver for container"
      ]
    },
    "secondary_viz": {
      "library": "recharts",
      "use_cases": [
        "Win rate trend line (7d/30d)",
        "Confidence distribution histogram",
        "Signals per coin stacked bar"
      ],
      "install": "npm i recharts"
    }
  },

  "motion_and_microinteractions": {
    "library": {
      "name": "framer-motion",
      "install": "npm i framer-motion",
      "usage": "Entrance for cards, hover lift, subtle panel transitions"
    },
    "principles": [
      "Fast UI: 120–180ms for hover, 180–240ms for panel transitions",
      "Use transform-based animations (translate/scale) for performance",
      "Respect prefers-reduced-motion"
    ],
    "recipes": {
      "card_hover": "hover:-translate-y-[1px] hover:shadow-[var(--shadow-elev-1)] hover:border-[color:var(--stroke-strong)] transition-[box-shadow,border-color,background-color] duration-150",
      "button_press": "active:scale-[0.98] transition-[background-color,border-color,box-shadow] duration-150",
      "tab_indicator": "Animate underline/active pill with layoutId (framer-motion)"
    }
  },

  "ui_patterns": {
    "signal_direction_badges": {
      "long": {
        "label": "LONG",
        "classes": "bg-emerald-500/15 text-emerald-300 border border-emerald-500/25"
      },
      "short": {
        "label": "SHORT",
        "classes": "bg-red-500/15 text-red-300 border border-red-500/25"
      },
      "no_trade": {
        "label": "NO TRADE",
        "classes": "bg-zinc-500/15 text-zinc-200 border border-zinc-500/25"
      }
    },
    "confidence_meter": {
      "component": "Progress",
      "rule": "Color by confidence: <60 neutral, 60-79 cyan, >=80 teal",
      "classes": {
        "low": "[&>div]:bg-zinc-500",
        "mid": "[&>div]:bg-sky-400",
        "high": "[&>div]:bg-teal-400"
      }
    },
    "tables": {
      "density": "Compact rows for traders: h-10 rows, sticky header",
      "tailwind": "text-sm",
      "row_hover": "hover:bg-white/3"
    },
    "filters": {
      "pattern": "Use a sticky filter bar on history page (top-0) with blur",
      "tailwind": "sticky top-0 z-20 bg-background/70 backdrop-blur border-b"
    }
  },

  "copy_and_localization_vi": {
    "tone": "Ngắn gọn, chuẩn trader, tránh văn phong marketing",
    "key_labels": {
      "dashboard": "Tổng quan",
      "chart": "Biểu đồ",
      "history": "Lịch sử",
      "settings": "Cài đặt",
      "signal": "Tín hiệu",
      "confidence": "Độ tin cậy",
      "entry": "Điểm vào",
      "stop_loss": "Cắt lỗ (SL)",
      "take_profit": "Chốt lời (TP)",
      "reasons": "Lý do",
      "timeframe": "Khung thời gian",
      "win_rate": "Tỷ lệ thắng"
    },
    "status_strings": {
      "loading": "Đang tải dữ liệu…",
      "no_data": "Chưa có dữ liệu.",
      "error": "Có lỗi xảy ra. Vui lòng thử lại."
    }
  },

  "accessibility": {
    "requirements": [
      "WCAG AA contrast for text on dark surfaces",
      "Visible focus ring using --ring (teal)",
      "Keyboard navigable timeframe selector and tables",
      "prefers-reduced-motion support"
    ],
    "focus_styles": "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"
  },

  "testing_attributes": {
    "rule": "All interactive and key informational elements MUST include data-testid (kebab-case).",
    "examples": [
      "data-testid=\"dashboard-coin-btc-card\"",
      "data-testid=\"chart-timeframe-selector\"",
      "data-testid=\"signal-detail-entry-price\"",
      "data-testid=\"history-filters-coin-select\"",
      "data-testid=\"notifications-enable-switch\""
    ]
  },

  "imagery_and_textures": {
    "image_urls": [
      {
        "category": "background-texture",
        "description": "Subtle dark grid texture for app background overlay (very low opacity)",
        "url": "https://images.unsplash.com/photo-1651604454911-fdfb0edde727?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA1NzR8MHwxfHNlYXJjaHwyfHxhYnN0cmFjdCUyMGRhcmslMjBncmlkJTIwdGV4dHVyZXxlbnwwfHx8YmxhY2t8MTc3NjE5OTU5OHww&ixlib=rb-4.1.0&q=85"
      },
      {
        "category": "background-texture",
        "description": "Industrial dark frame texture for section separators / empty states",
        "url": "https://images.unsplash.com/photo-1630608725231-3310f4fc786b?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA1NzR8MHwxfHNlYXJjaHwzfHxhYnN0cmFjdCUyMGRhcmslMjBncmlkJTIwdGV4dHVyZXxlbnwwfHx8YmxhY2t8MTc3NjE5OTU5OHww&ixlib=rb-4.1.0&q=85"
      },
      {
        "category": "background-accent",
        "description": "Dark wave lines for chart page header accent (use as masked overlay, opacity 0.08)",
        "url": "https://images.unsplash.com/photo-1635614017406-7c192d832072?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NTYxOTB8MHwxfHNlYXJjaHwxfHxkYXJrJTIwYWJzdHJhY3QlMjB3YXZlJTIwbGluZXN8ZW58MHx8fGJsdWV8MTc3NjE5OTYwMXww&ixlib=rb-4.1.0&q=85"
      }
    ],
    "usage_notes": [
      "Never use these images as full-bleed hero backgrounds; only as subtle overlays.",
      "Apply via CSS background-image with mix-blend-mode: overlay; opacity <= var(--noise-opacity)."
    ]
  },

  "instructions_to_main_agent": {
    "global_setup": [
      "Set <html class=\"dark\"> by default (no theme toggle in v1 unless requested).",
      "Replace default App.css centered header styles; avoid .App { text-align:center }.",
      "Update /app/frontend/src/index.css tokens: keep shadcn HSL variables but override .dark values to the palette above.",
      "Add Google Fonts imports for Space Grotesk + Manrope (and optional IBM Plex Mono) in index.html or CSS.",
      "Ensure every Button/Input/Select/Switch/Tab trigger/Table row action has data-testid.",
      "Use lucide-react icons (no emoji)."
    ],
    "page_build_order": [
      "Dashboard (coin cards + signal feed + win rate KPI)",
      "Chart page (Lightweight Charts + timeframe selector + signal detail)",
      "History page (filters + table + win rate charts)",
      "Settings (notifications toggle + refresh interval + sound)"
    ],
    "component_conventions_js": [
      "Use .js files and named exports for components.",
      "Pages default export.",
      "Prefer shadcn components from /src/components/ui; do not use raw HTML dropdown/calendar/toast."
    ]
  },

  "appendix_general_ui_ux_design_guidelines": "<General UI UX Design Guidelines>  \n    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms\n    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text\n   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json\n\n **GRADIENT RESTRICTION RULE**\nNEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc\nNEVER use dark gradients for logo, testimonial, footer etc\nNEVER let gradients cover more than 20% of the viewport.\nNEVER apply gradients to text-heavy content or reading areas.\nNEVER use gradients on small UI elements (<100px width).\nNEVER stack multiple gradient layers in the same viewport.\n\n**ENFORCEMENT RULE:**\n    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors\n\n**How and where to use:**\n   • Section backgrounds (not content backgrounds)\n   • Hero section header content. Eg: dark to light to dark color\n   • Decorative overlays and accent elements only\n   • Hero section with 2-3 mild color\n   • Gradients creation can be done for any angle say horizontal, vertical or diagonal\n\n- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**\n\n</Font Guidelines>\n\n- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. \n   \n- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.\n\n- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.\n   \n- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly\n    Eg: - if it implies playful/energetic, choose a colorful scheme\n           - if it implies monochrome/minimal, choose a black–white/neutral scheme\n\n**Component Reuse:**\n\t- Prioritize using pre-existing components from src/components/ui when applicable\n\t- Create new components that match the style and conventions of existing components when needed\n\t- Examine existing components to understand the project's component patterns before creating new ones\n\n**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component\n\n**Best Practices:**\n\t- Use Shadcn/UI as the primary component library for consistency and accessibility\n\t- Import path: ./components/[component-name]\n\n**Export Conventions:**\n\t- Components MUST use named exports (export const ComponentName = ...)\n\t- Pages MUST use default exports (export default function PageName() {...})\n\n**Toasts:**\n  - Use `sonner` for toasts\"\n  - Sonner component are located in `/app/src/components/ui/sonner.tsx`\n\nUse 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.\n</General UI UX Design Guidelines>"
}
