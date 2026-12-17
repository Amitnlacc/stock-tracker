import html
import requests
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Deep-Tech Intraday Scanner",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ==============================================================================
# 0. MOBILE & TABLET RESPONSIVE CSS
# ==============================================================================
st.markdown(
    """
    <style>
    /* Tighter margins on mobile & tablet so content uses full screen width */
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 2rem;
    }
    @media (max-width: 768px) {
        .block-container {
            padding-left: 0.75rem !important;
            padding-right: 0.75rem !important;
            padding-top: 0.75rem !important;
        }
        h1 { font-size: 1.55rem !important; line-height: 1.25 !important; }
        h2 { font-size: 1.25rem !important; }
        h3 { font-size: 1.08rem !important; }
    }

    /* Thumb-friendly tap targets for buttons and tabs */
    .stButton > button,
    .stDownloadButton > button,
    .stLinkButton > a {
        min-height: 44px;
        border-radius: 10px;
        font-weight: 600;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        flex-wrap: wrap;
    }
    .stTabs [data-baseweb="tab"] {
        min-height: 42px;
        padding: 8px 14px;
        font-weight: 600;
    }

    /* Wrapping filter value chips */
    .pill-wrap {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin: 8px 0 6px 0;
    }
    .pill {
        background: rgba(128, 128, 128, 0.12);
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 999px;
        padding: 5px 11px;
        font-size: 0.84rem;
        line-height: 1.3;
    }
    .pill b { font-weight: 700; }

    /* Responsive mobile/tablet stock cards */
    .stock-card {
        border: 1px solid rgba(128, 128, 128, 0.28);
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 10px;
        background: rgba(128, 128, 128, 0.04);
    }
    .card-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 10px;
        margin-bottom: 8px;
    }
    .card-ticker {
        font-size: 1.12rem;
        font-weight: 700;
        line-height: 1.2;
    }
    .card-name {
        font-size: 0.86rem;
        opacity: 0.82;
        margin-top: 2px;
    }
    .card-industry {
        display: inline-block;
        margin-top: 5px;
        font-size: 0.75rem;
        padding: 2px 8px;
        border-radius: 6px;
        background: rgba(59, 130, 246, 0.14);
        border: 1px solid rgba(59, 130, 246, 0.28);
    }
    .card-price-box {
        text-align: right;
        white-space: nowrap;
    }
    .card-price {
        font-size: 1.12rem;
        font-weight: 700;
    }
    .chg-pos {
        color: #16a34a;
        font-weight: 700;
        font-size: 0.92rem;
    }
    .chg-neg {
        color: #dc2626;
        font-weight: 700;
        font-size: 0.92rem;
    }
    .chg-flat {
        opacity: 0.75;
        font-weight: 600;
        font-size: 0.92rem;
    }

    /* Auto-fitting KPI grid: 2-3 cols on phone, 4-6 cols on tablet/desktop */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(98px, 1fr));
        gap: 8px;
        margin-top: 10px;
        padding-top: 10px;
        border-top: 1px solid rgba(128, 128, 128, 0.18);
    }
    .kpi-cell {
        background: rgba(128, 128, 128, 0.08);
        border-radius: 8px;
        padding: 6px 8px;
    }
    .kpi-label {
        font-size: 0.72rem;
        opacity: 0.72;
        text-transform: uppercase;
        letter-spacing: 0.02em;
    }
    .kpi-val {
        font-size: 0.93rem;
        font-weight: 700;
        margin-top: 1px;
    }

    /* Knowledge base cards */
    .kb-card {
        border: 1px solid rgba(128, 128, 128, 0.25);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
        background: rgba(128, 128, 128, 0.04);
    }
    .kb-title {
        font-size: 1rem;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .kb-meta {
        font-size: 0.82rem;
        opacity: 0.78;
        margin-bottom: 6px;
    }
    .kb-body {
        font-size: 0.9rem;
        line-height: 1.45;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Deep-Tech Intraday Scanner")
st.caption("US & India • 100% dynamic across 11 approved sectors • Zero hardcoded tickers")

# ==============================================================================
# 1. APPROVED SECTORS -> OFFICIAL TRADINGVIEW INDUSTRY MAPPING (NO TICKERS)
# ==============================================================================
SECTOR_INDUSTRIES = {
    "Core Tech & AI Chips": [
        "Semiconductors",
        "Computer Processing Hardware",
        "Packaged Software",
        "Internet Software/Services",
    ],
    "Robotics & Humanoid Parts": [
        "Industrial Machinery",
        "Electronic Components",
        "Electronic Equipment/Instruments",
        "Electrical Products",
    ],
    "Drones, eVTOL & Counter-Drone": [
        "Aerospace & Defense",
        "Electronic Equipment/Instruments",
    ],
    "Space & Aerospace Tech": [
        "Aerospace & Defense",
        "Telecommunications Equipment",
    ],
    "Quantum Computing": [
        "Computer Processing Hardware",
        "Packaged Software",
        "Semiconductors",
    ],
    "Semicon Equipment & AI Hardware": [
        "Electronic Production Equipment",
        "Computer Peripherals",
        "Computer Communications",
    ],
    "Defense Electronics & Warfare": [
        "Aerospace & Defense",
    ],
    "Cybersecurity & Post-Quantum": [
        "Packaged Software",
        "Information Technology Services",
    ],
    "Autonomous Mobility & Edge AI": [
        "Motor Vehicles",
        "Electronic Equipment/Instruments",
        "Semiconductors",
    ],
    "Medical & Surgical Robotics": [
        "Medical Specialties",
    ],
    "AI Power & Electrical Products": [
        "Electrical Products",
    ],
}
ALL_SECTORS = list(SECTOR_INDUSTRIES.keys())


# ==============================================================================
# 2. HELPER FUNCTIONS
# ==============================================================================
def format_mcap(val: int, us_market: bool) -> str:
    if us_market:
        return f"${val / 1_000_000_000:.1f}B" if val >= 1_000_000_000 else f"${val / 1_000_000:.0f}M"
    return f"₹{val / 10_000_000:,.0f} Cr"


def fmt_val(val, fmt="{:.2f}", prefix="", suffix=""):
    if pd.isna(val):
        return "—"
    try:
        return f"{prefix}{fmt.format(float(val))}{suffix}"
    except (ValueError, TypeError):
        return "—"


def fmt_vol(val):
    if pd.isna(val):
        return "—"
    try:
        v = float(val)
        if v >= 1_000_000:
            return f"{v / 1_000_000:.2f}M"
        if v >= 1_000:
            return f"{v / 1_000:.0f}K"
        return f"{int(v)}"
    except (ValueError, TypeError):
        return "—"


def get_dynamic_industries(sectors: list):
    industries = set()
    industry_to_sectors = {}
    for sec in sectors:
        for ind in SECTOR_INDUSTRIES[sec]:
            industries.add(ind)
            industry_to_sectors.setdefault(ind, []).append(sec)
    return sorted(industries), industry_to_sectors


def run_tv_scan(market: str, columns: list, filters: list, sort_by: str, sort_order: str, limit: int):
    url = f"https://scanner.tradingview.com/{market}/scan"
    payload = {
        "markets": [market],
        "symbols": {"query": {"types": []}, "tickers": []},
        "options": {"lang": "en"},
        "columns": columns,
        "filter": filters,
        "sort": {"sortBy": sort_by, "sortOrder": sort_order, "nullsFirst": False},
        "range": [0, limit],
    }
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Content-Type": "application/json",
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=15)
    resp.raise_for_status()
    data = resp.json()

    total_count = data.get("totalCount", 0)
    rows = data.get("data", [])
    records = [{"ticker": row["s"], **dict(zip(columns, row["d"]))} for row in rows]
    return total_count, pd.DataFrame(records)


def resolve_sort(sort_choice: str, default_col: str, default_order: str, is_premarket: bool):
    if is_premarket or sort_choice == "Preset Default":
        return default_col, default_order
    sort_map = {
        "Relative Volume (Highest First)": ("relative_volume_10d_calc", "desc"),
        "Day % Change (Top Gainers)": ("change", "desc"),
        "Day % Change (Top Losers)": ("change", "asc"),
        "From Open % (Strongest Intraday)": ("change_from_open", "desc"),
        "1-Week Performance %": ("Perf.W", "desc"),
        "Daily Volatility %": ("Volatility.D", "desc"),
    }
    return sort_map[sort_choice]


def build_dynamic_query(preset_name, industries, is_us, base, tf, timeframe, sort_choice, keyword_filter):
    rsi_c = f"RSI{tf}"
    ema20_c = f"EMA20{tf}"
    ema50_c = f"EMA50{tf}"
    macd_c = f"MACD.macd{tf}"
    macd_sig_c = f"MACD.signal{tf}"
    adx_c = f"ADX{tf}"
    tf_label = "Daily" if timeframe.startswith("Daily") else timeframe
    cur = base["currency"]

    industry_filter = {"left": "industry", "operation": "in_range", "right": industries}

    if preset_name.startswith("6."):
        cols = [
            "name", "description", "industry", "close",
            "premarket_close", "premarket_change", "premarket_volume",
            "volume", "market_cap_basic",
        ]
        filters = [
            {"left": "exchange", "operation": "in_range", "right": ["NASDAQ", "NYSE"]},
            {"left": "type", "operation": "equal", "right": "stock"},
            industry_filter,
            {"left": "premarket_change", "operation": "greater", "right": 2.0},
            {"left": "premarket_volume", "operation": "greater", "right": 50_000},
            {"left": "close", "operation": "in_range", "right": [base["min_price"], base["max_price"]]},
        ]
        if keyword_filter:
            filters.append({"left": "description", "operation": "match", "right": keyword_filter})

        sort_by, sort_order = resolve_sort(sort_choice, "premarket_change", "desc", is_premarket=True)
        desc = "US stocks gapping higher in pre-market trading on active volume before the 9:30 AM ET open."
        criteria_rows = [
            {"Category": "Scope", "Filter": "Exchanges", "Value / Rule": "NASDAQ, NYSE"},
            {"Category": "Scope", "Filter": "Industries", "Value / Rule": f"{len(industries)} approved"},
            {"Category": "Liquidity", "Filter": "Price", "Value / Rule": f"{cur}{base['min_price']:,.0f}–{cur}{base['max_price']:,.0f}"},
            {"Category": "Pre-Market", "Filter": "Pre-Mkt Chg", "Value / Rule": "> +2.0%"},
            {"Category": "Pre-Market", "Filter": "Pre-Mkt Vol", "Value / Rule": "> 50,000"},
        ]
        if keyword_filter:
            criteria_rows.append({"Category": "Scope", "Filter": "Keyword", "Value / Rule": f'"{keyword_filter}"'})
        return cols, filters, sort_by, sort_order, None, None, desc, criteria_rows

    cols = [
        "name", "description", "industry", "exchange",
        "close", "change", "change_from_open", "Perf.W", "Perf.1M",
        "volume", "average_volume_10d_calc", "relative_volume_10d_calc",
        "beta_1_year", "Volatility.D", "price_earnings_ttm", "market_cap_basic",
        "VWAP", "ATR", ema20_c, ema50_c, macd_c, macd_sig_c, rsi_c, adx_c,
    ]

    eff_avg_vol = base["min_avg_vol"] * 2 if preset_name.startswith("4.") else base["min_avg_vol"]
    eff_mcap = base["quality_mcap"] if preset_name.startswith("5.") else base["min_mcap"]

    filters = [
        {"left": "exchange", "operation": "in_range", "right": base["exchanges"]},
        {"left": "type", "operation": "equal", "right": "stock"},
        industry_filter,
        {"left": "close", "operation": "in_range", "right": [base["min_price"], base["max_price"]]},
        {"left": "average_volume_10d_calc", "operation": "egreater", "right": eff_avg_vol},
        {"left": "market_cap_basic", "operation": "egreater", "right": eff_mcap},
    ]

    criteria_rows = [
        {"Category": "Scope", "Filter": "Exchanges", "Value / Rule": ", ".join(base["exchanges"])},
        {"Category": "Scope", "Filter": "Industries", "Value / Rule": f"{len(industries)} approved"},
        {"Category": "Liquidity", "Filter": "Price", "Value / Rule": f"{cur}{base['min_price']:,.0f}–{cur}{base['max_price']:,.0f}"},
        {"Category": "Liquidity", "Filter": "10D Avg Vol", "Value / Rule": f">= {eff_avg_vol:,}"},
        {"Category": "Liquidity", "Filter": "Market Cap", "Value / Rule": f">= {format_mcap(eff_mcap, is_us)}"},
    ]

    default_sort_col = "relative_volume_10d_calc"
    default_sort_order = "desc"
    desc = ""

    if preset_name.startswith("0."):
        desc = "All liquid stocks across your approved sectors ranked purely by performance—no technical entry triggers."
        default_sort_col = "change"
        criteria_rows.append({"Category": "Strategy", "Filter": "Triggers", "Value / Rule": "Liquidity & Sector Scope only"})

    elif preset_name.startswith("1."):
        desc = "Early-session 'Gap & Go' long movers pushing higher above open on heavy relative volume."
        filters += [
            {"left": "relative_volume_10d_calc", "operation": "egreater", "right": 1.8},
            {"left": "change", "operation": "in_range", "right": [2.0, 12.0]},
            {"left": "change_from_open", "operation": "egreater", "right": 0.5},
            {"left": "beta_1_year", "operation": "egreater", "right": 1.2},
            {"left": "close", "operation": "greater", "right": "VWAP"},
            {"left": "close", "operation": "greater", "right": ema20_c},
            {"left": rsi_c, "operation": "in_range", "right": [55, 78]},
        ]
        criteria_rows += [
            {"Category": "Momentum", "Filter": "RVOL", "Value / Rule": ">= 1.8x"},
            {"Category": "Momentum", "Filter": "Day Chg", "Value / Rule": "+2% to +12%"},
            {"Category": "Momentum", "Filter": "From Open", "Value / Rule": ">= +0.5%"},
            {"Category": "Volatility", "Filter": "1Y Beta", "Value / Rule": ">= 1.2"},
            {"Category": "Technical", "Filter": "Trend", "Value / Rule": f"Price > VWAP & EMA20 ({tf_label})"},
            {"Category": "Technical", "Filter": f"RSI ({tf_label})", "Value / Rule": "55–78"},
        ]

    elif preset_name.startswith("2."):
        desc = "Best overall buy setup: confirmed institutional uptrend above VWAP with strong volume and trend strength."
        filters += [
            {"left": "relative_volume_10d_calc", "operation": "egreater", "right": 1.5},
            {"left": "change", "operation": "egreater", "right": 1.5},
            {"left": "Volatility.D", "operation": "egreater", "right": 2.0},
            {"left": "close", "operation": "greater", "right": "VWAP"},
            {"left": ema20_c, "operation": "greater", "right": ema50_c},
            {"left": macd_c, "operation": "egreater", "right": macd_sig_c},
            {"left": adx_c, "operation": "egreater", "right": 22},
            {"left": rsi_c, "operation": "in_range", "right": [55, 72]},
        ]
        criteria_rows += [
            {"Category": "Momentum", "Filter": "RVOL", "Value / Rule": ">= 1.5x"},
            {"Category": "Momentum", "Filter": "Day Chg", "Value / Rule": ">= +1.5%"},
            {"Category": "Volatility", "Filter": "Daily Vol", "Value / Rule": ">= 2.0%"},
            {"Category": "Technical", "Filter": "VWAP", "Value / Rule": "Price > VWAP"},
            {"Category": "Technical", "Filter": f"EMA ({tf_label})", "Value / Rule": "EMA20 > EMA50"},
            {"Category": "Technical", "Filter": f"MACD ({tf_label})", "Value / Rule": "MACD >= Signal"},
            {"Category": "Technical", "Filter": f"ADX ({tf_label})", "Value / Rule": ">= 22"},
            {"Category": "Technical", "Filter": f"RSI ({tf_label})", "Value / Rule": "55–72"},
        ]

    elif preset_name.startswith("3."):
        desc = "Short-selling setup: weak stocks breaking down below VWAP and EMA20 on heavy selling volume."
        filters += [
            {"left": "relative_volume_10d_calc", "operation": "egreater", "right": 1.5},
            {"left": "change", "operation": "eless", "right": -1.5},
            {"left": "beta_1_year", "operation": "egreater", "right": 1.2},
            {"left": "close", "operation": "less", "right": "VWAP"},
            {"left": "close", "operation": "less", "right": ema20_c},
            {"left": macd_c, "operation": "eless", "right": macd_sig_c},
            {"left": rsi_c, "operation": "in_range", "right": [25, 45]},
        ]
        default_sort_col = "change"
        default_sort_order = "asc"
        criteria_rows += [
            {"Category": "Momentum", "Filter": "RVOL", "Value / Rule": ">= 1.5x"},
            {"Category": "Momentum", "Filter": "Day Chg", "Value / Rule": "<= -1.5%"},
            {"Category": "Volatility", "Filter": "1Y Beta", "Value / Rule": ">= 1.2"},
            {"Category": "Technical", "Filter": "Trend", "Value / Rule": f"Price < VWAP & EMA20 ({tf_label})"},
            {"Category": "Technical", "Filter": f"MACD ({tf_label})", "Value / Rule": "MACD <= Signal"},
            {"Category": "Technical", "Filter": f"RSI ({tf_label})", "Value / Rule": "25–45"},
        ]

    elif preset_name.startswith("4."):
        desc = "High-volatility scalping setup: fastest-moving, ultra-liquid stocks in either direction."
        filters += [
            {"left": "relative_volume_10d_calc", "operation": "egreater", "right": 2.0},
            {"left": "beta_1_year", "operation": "egreater", "right": 1.5},
            {"left": "Volatility.D", "operation": "egreater", "right": 3.0},
            {"left": adx_c, "operation": "egreater", "right": 25},
        ]
        default_sort_col = "Volatility.D"
        criteria_rows += [
            {"Category": "Momentum", "Filter": "RVOL", "Value / Rule": ">= 2.0x"},
            {"Category": "Volatility", "Filter": "1Y Beta", "Value / Rule": ">= 1.5"},
            {"Category": "Volatility", "Filter": "Daily Vol", "Value / Rule": ">= 3.0%"},
            {"Category": "Technical", "Filter": f"ADX ({tf_label})", "Value / Rule": ">= 25"},
            {"Category": "Direction", "Filter": "Bias", "Value / Rule": "Long or Short"},
        ]

    elif preset_name.startswith("5."):
        desc = "Safest buy setup: larger, profitable companies (P/E 5–45) trending cleanly above VWAP."
        filters += [
            {"left": "relative_volume_10d_calc", "operation": "egreater", "right": 1.3},
            {"left": "change", "operation": "egreater", "right": 1.0},
            {"left": "price_earnings_ttm", "operation": "in_range", "right": [5, 45]},
            {"left": "close", "operation": "greater", "right": "VWAP"},
            {"left": ema20_c, "operation": "greater", "right": ema50_c},
            {"left": rsi_c, "operation": "in_range", "right": [52, 70]},
        ]
        criteria_rows += [
            {"Category": "Valuation", "Filter": "P/E (TTM)", "Value / Rule": "5–45"},
            {"Category": "Momentum", "Filter": "RVOL", "Value / Rule": ">= 1.3x"},
            {"Category": "Momentum", "Filter": "Day Chg", "Value / Rule": ">= +1.0%"},
            {"Category": "Technical", "Filter": "Trend", "Value / Rule": f"Price > VWAP & EMA20 > EMA50 ({tf_label})"},
            {"Category": "Technical", "Filter": f"RSI ({tf_label})", "Value / Rule": "52–70"},
        ]

    if keyword_filter:
        filters.append({"left": "description", "operation": "match", "right": keyword_filter})
        criteria_rows.append({"Category": "Scope", "Filter": "Keyword", "Value / Rule": f'"{keyword_filter}"'})

    sort_by, sort_order = resolve_sort(sort_choice, default_sort_col, default_sort_order, is_premarket=False)
    return cols, filters, sort_by, sort_order, rsi_c, adx_c, desc, criteria_rows


def render_stock_card(row, cur: str, is_premarket: bool, rsi_c: str, adx_c: str):
    """Render a responsive, thumb-friendly stock card for mobile and tablet screens."""
    ticker = html.escape(str(row.get("ticker", "")))
    name = html.escape(str(row.get("description", "")))
    industry = html.escape(str(row.get("industry", "")))
    chart_url = str(row.get("Chart", ""))

    if is_premarket:
        price_val = fmt_val(row.get("premarket_close", row.get("close")), "{:.2f}", prefix=cur)
        chg_raw = row.get("premarket_change")
        chg_str = fmt_val(chg_raw, "{:+.2f}", suffix="% Pre-Mkt")
        kpis = [
            ("Last Close", fmt_val(row.get("close"), "{:.2f}", prefix=cur)),
            ("Pre-Mkt Vol", fmt_vol(row.get("premarket_volume"))),
            ("Day Vol", fmt_vol(row.get("volume"))),
        ]
    else:
        price_val = fmt_val(row.get("close"), "{:.2f}", prefix=cur)
        chg_raw = row.get("change")
        chg_str = fmt_val(chg_raw, "{:+.2f}", suffix="%")
        kpis = [
            ("RVOL", fmt_val(row.get("relative_volume_10d_calc"), "{:.2f}", suffix="x")),
            ("Dist VWAP", fmt_val(row.get("Dist VWAP %"), "{:+.2f}", suffix="%")),
            ("From Open", fmt_val(row.get("change_from_open"), "{:+.2f}", suffix="%")),
            ("Beta", fmt_val(row.get("beta_1_year"), "{:.2f}")),
            ("ATR %", fmt_val(row.get("ATR %"), "{:.2f}", suffix="%")),
            ("RSI", fmt_val(row.get(rsi_c), "{:.1f}")),
            ("ADX", fmt_val(row.get(adx_c), "{:.1f}")),
            ("P/E", fmt_val(row.get("price_earnings_ttm"), "{:.1f}")),
            ("1W %", fmt_val(row.get("Perf.W"), "{:+.1f}", suffix="%")),
            ("Volume", fmt_vol(row.get("volume"))),
        ]

    chg_class = "chg-flat"
    if pd.notna(chg_raw):
        chg_class = "chg-pos" if float(chg_raw) > 0 else ("chg-neg" if float(chg_raw) < 0 else "chg-flat")

    kpi_html = "".join(
        f'<div class="kpi-cell"><div class="kpi-label">{lbl}</div><div class="kpi-val">{val}</div></div>'
        for lbl, val in kpis
    )

    st.markdown(
        f"""
        <div class="stock-card">
            <div class="card-header">
                <div>
                    <div class="card-ticker">{ticker}</div>
                    <div class="card-name">{name}</div>
                    <span class="card-industry">{industry}</span>
                </div>
                <div class="card-price-box">
                    <div class="card-price">{price_val}</div>
                    <div class="{chg_class}">{chg_str}</div>
                </div>
            </div>
            <div class="kpi-grid">{kpi_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.link_button(f"Open {row.get('name', ticker)} Chart on TradingView", chart_url, width="stretch")


# ==============================================================================
# 3. MAIN APPLICATION TABS
# ==============================================================================
tab_scanner, tab_kb = st.tabs(["Stock Scanner", "Knowledge Base"])

# ------------------------------------------------------------------------------
# TAB 1: MOBILE & TABLET FRIENDLY STOCK SCANNER
# ------------------------------------------------------------------------------
with tab_scanner:
    # --- Primary Quick Controls (Always visible on Mobile, Tablet & Desktop) ---
    with st.container(border=True):
        c_mkt, c_pre = st.columns([1, 2])
        with c_mkt:
            market_choice = st.selectbox("Market", ["US (NYSE/NASDAQ)", "India (NSE)"])
        is_us = "US" in market_choice
        market_code = "america" if is_us else "india"

        preset_options = [
            "2. VWAP Trend Breakout (Best Buy)",
            "5. Quality Liquid Momentum (Safest Buy)",
            "1. Opening Momentum (Gap & Go Long)",
            "3. Intraday Breakdown (Short)",
            "4. High-Beta Scalper (Fast Movers)",
            "0. Top Performers (Liquidity Filter Only)",
        ]
        if is_us:
            preset_options.append("6. US Pre-Market Gappers")

        with c_pre:
            preset = st.selectbox("Strategy Preset", preset_options)

        with st.expander("Sectors, Ranking, Timeframe & Keyword Settings", expanded=False):
            selected_sectors = st.multiselect(
                "Active Sectors (All 11 Approved)",
                options=ALL_SECTORS,
                default=ALL_SECTORS,
            )
            a1, a2, a3 = st.columns(3)
            with a1:
                sort_choice = st.selectbox(
                    "Rank Results By",
                    [
                        "Preset Default",
                        "Relative Volume (Highest First)",
                        "Day % Change (Top Gainers)",
                        "Day % Change (Top Losers)",
                        "From Open % (Strongest Intraday)",
                        "1-Week Performance %",
                        "Daily Volatility %",
                    ],
                )
            with a2:
                timeframe = st.selectbox(
                    "Indicator Timeframe",
                    ["Daily (Default)", "5m", "15m", "1h"],
                    help="Applies to RSI, MACD, EMA, and ADX filters.",
                )
            with a3:
                max_rows = st.slider("Max Stocks", 10, 100, 30, 5)

            keyword_filter = st.text_input(
                "Optional Company Name Keyword",
                placeholder="e.g. robot, quantum, aero, space, cyber",
            ).strip()

        run_scan = st.button("Run Dynamic Scan", type="primary", width="stretch")

    # Build active preset query & criteria
    tf_map = {"Daily (Default)": "", "5m": "|5", "15m": "|15", "1h": "|60"}
    tf = tf_map[timeframe]
    base = {
        "exchanges": ["NASDAQ", "NYSE"] if is_us else ["NSE"],
        "min_price": 5.0 if is_us else 100.0,
        "max_price": 2000.0 if is_us else 15000.0,
        "min_avg_vol": 1_000_000 if is_us else 500_000,
        "min_mcap": 500_000_000 if is_us else 50_000_000_000,
        "quality_mcap": 2_000_000_000 if is_us else 100_000_000_000,
        "currency": "$" if is_us else "₹",
    }

    industries, industry_to_sectors = get_dynamic_industries(selected_sectors)
    cols, filters, sort_by, sort_order, rsi_c, adx_c, preset_desc, criteria_rows = build_dynamic_query(
        preset, industries, is_us, base, tf, timeframe, sort_choice, keyword_filter
    )

    # --- Active Preset Filter Values (Compact Responsive Pills + Expandable Table) ---
    with st.container(border=True):
        st.markdown(f"**Active Preset Values — {preset}**")
        st.caption(f"{preset_desc} • Timeframe: **{timeframe}** • Ranked by: **{sort_by} ({sort_order.upper()})**")

        pills_html = "".join(
            f'<span class="pill"><b>{html.escape(r["Filter"])}:</b> {html.escape(r["Value / Rule"])}</span>'
            for r in criteria_rows
        )
        st.markdown(f'<div class="pill-wrap">{pills_html}</div>', unsafe_allow_html=True)

        with st.expander(f"Full Preset Criteria Table & {len(industries)} Mapped Industries"):
            st.dataframe(pd.DataFrame(criteria_rows), width="stretch", hide_index=True)
            if industries:
                st.caption("Mapped TradingView Industries:")
                st.write(", ".join(f"`{ind}`" for ind in industries))
            else:
                st.warning("No sectors selected. Open Settings above to select at least one sector.")

    # --- Execute Scan & Persist in Session State ---
    if run_scan:
        if not selected_sectors:
            st.session_state["scan_error"] = "Select at least one sector in Settings first."
        else:
            st.session_state.pop("scan_error", None)
            with st.spinner(f"Scanning {market_choice} across {len(industries)} industries..."):
                try:
                    total_count, df = run_tv_scan(market_code, cols, filters, sort_by, sort_order, max_rows)
                    st.session_state["last_scan"] = {
                        "df": df,
                        "total_count": total_count,
                        "preset": preset,
                        "market_choice": market_choice,
                        "market_code": market_code,
                        "sort_by": sort_by,
                        "rsi_c": rsi_c,
                        "adx_c": adx_c,
                        "currency": base["currency"],
                        "is_premarket": preset.startswith("6."),
                        "industry_to_sectors": industry_to_sectors,
                    }
                except Exception as e:
                    st.session_state["scan_error"] = f"Scanner error: {e}"

    # --- Render Scan Results ---
    if "scan_error" in st.session_state:
        st.error(st.session_state["scan_error"])
    elif "last_scan" in st.session_state:
        res = st.session_state["last_scan"]
        df = res["df"].copy()

        if res["preset"] != preset or res["market_choice"] != market_choice:
            st.info(
                f"Showing previous scan (**{res['preset']}** on **{res['market_choice']}**). "
                "Tap **Run Dynamic Scan** to refresh."
            )

        st.success(
            f"**{res['total_count']}** matches on **{res['market_choice']}** "
            f"(showing top **{len(df)}** by `{res['sort_by']}`)"
        )

        if not df.empty:
            df["Chart"] = "https://www.tradingview.com/chart/?symbol=" + df["ticker"]
            df["Sector Group"] = df["industry"].map(
                lambda ind: " | ".join(res["industry_to_sectors"].get(ind, [])) or ind
            )

            if not res["is_premarket"]:
                close_num = pd.to_numeric(df["close"], errors="coerce")
                atr_num = pd.to_numeric(df["ATR"], errors="coerce")
                vwap_num = pd.to_numeric(df["VWAP"], errors="coerce").replace(0, pd.NA)
                chg_num = pd.to_numeric(df["change"], errors="coerce")
                rvol_num = pd.to_numeric(df["relative_volume_10d_calc"], errors="coerce")

                df["ATR %"] = ((atr_num / close_num) * 100).round(2)
                df["Dist VWAP %"] = (((close_num - vwap_num) / vwap_num) * 100).round(2)

                # Responsive 2x2 summary metrics (clean on phones & tablets)
                m1, m2 = st.columns(2)
                m3, m4 = st.columns(2)
                m1.metric("Total Matches", f"{res['total_count']}")
                m2.metric("Avg Day Chg %", f"{chg_num.mean():.2f}%" if chg_num.notna().any() else "N/A")
                m3.metric("Top RVOL", f"{rvol_num.max():.2f}x" if rvol_num.notna().any() else "N/A")
                if chg_num.notna().any():
                    top_idx = chg_num.idxmax()
                    m4.metric("Top Gainer", f"{df.loc[top_idx, 'name']} ({chg_num.loc[top_idx]:+.2f}%)")
                else:
                    m4.metric("Top Gainer", "N/A")

            # Responsive Layout Switcher (Mobile Cards vs Tablet Compact vs Desktop Full)
            view_mode = (
                st.segmented_control(
                    "Display Layout",
                    options=["Cards (Mobile)", "Compact Table (Tablet)", "Full Table (Desktop)"],
                    default="Cards (Mobile)",
                )
                or "Cards (Mobile)"
            )

            if res["is_premarket"]:
                full_cols = [
                    "ticker", "description", "industry", "close",
                    "premarket_close", "premarket_change", "premarket_volume", "Chart",
                ]
                compact_cols = ["ticker", "premarket_close", "premarket_change", "premarket_volume", "Chart"]
                export_df = df[full_cols]
            else:
                full_cols = [
                    "ticker", "description", "industry", "close", "change",
                    "change_from_open", "Dist VWAP %", "Perf.W", "Perf.1M",
                    "relative_volume_10d_calc", "volume", "beta_1_year",
                    "ATR %", res["rsi_c"], res["adx_c"], "price_earnings_ttm", "Chart",
                ]
                compact_cols = [
                    "ticker", "close", "change", "Dist VWAP %",
                    "relative_volume_10d_calc", res["rsi_c"], "Chart",
                ]
                export_df = df[full_cols]

            col_cfg = {
                "close": st.column_config.NumberColumn(f"Price ({res['currency']})", format="%.2f"),
                "premarket_close": st.column_config.NumberColumn(f"Pre-Mkt ({res['currency']})", format="%.2f"),
                "premarket_change": st.column_config.NumberColumn("Pre-Mkt %", format="%.2f%%"),
                "change": st.column_config.NumberColumn("Day %", format="%.2f%%"),
                "change_from_open": st.column_config.NumberColumn("Open %", format="%.2f%%"),
                "Dist VWAP %": st.column_config.NumberColumn("VWAP %", format="%.2f%%"),
                "Perf.W": st.column_config.NumberColumn("1W %", format="%.2f%%"),
                "Perf.1M": st.column_config.NumberColumn("1M %", format="%.2f%%"),
                "relative_volume_10d_calc": st.column_config.NumberColumn("RVOL", format="%.2fx"),
                "beta_1_year": st.column_config.NumberColumn("Beta", format="%.2f"),
                "price_earnings_ttm": st.column_config.NumberColumn("P/E", format="%.1f"),
                "Chart": st.column_config.LinkColumn("Chart", display_text="Chart"),
            }

            if view_mode == "Cards (Mobile)":
                for _, row in df.iterrows():
                    render_stock_card(row, res["currency"], res["is_premarket"], res["rsi_c"], res["adx_c"])
            elif view_mode == "Compact Table (Tablet)":
                st.dataframe(df[compact_cols], width="stretch", hide_index=True, column_config=col_cfg)
            else:
                st.dataframe(export_df, width="stretch", hide_index=True, column_config=col_cfg)

            # Downloads
            st.divider()
            tickers_txt = ",".join(df["ticker"].tolist())
            d1, d2 = st.columns(2)
            with d1:
                st.download_button(
                    "Download Full CSV",
                    export_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"{res['market_code']}_dynamic_scan.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with d2:
                st.download_button(
                    "Download TradingView Watchlist (.txt)",
                    tickers_txt.encode("utf-8"),
                    file_name=f"{res['market_code']}_dynamic_tv_watchlist.txt",
                    mime="text/plain",
                    width="stretch",
                )
        else:
            st.warning(
                "0 stocks matched right now. Try switching to **Preset 0 (Top Performers)** "
                "or clearing your keyword filter."
            )
    else:
        st.info("Select your Market and Preset above, review the filter badges, and tap **Run Dynamic Scan**.")


# ------------------------------------------------------------------------------
# TAB 2: MOBILE & TABLET FRIENDLY KNOWLEDGE BASE
# ------------------------------------------------------------------------------
with tab_kb:
    st.subheader("Preset Categories & Metrics Knowledge Base")
    kb_search = st.text_input(
        "Search Knowledge Base",
        placeholder="Search e.g. VWAP, RVOL, Beta, P/E, Alpha, ADX, Liquidity...",
    ).strip().lower()

    def matches_search(*fields) -> bool:
        if not kb_search:
            return True
        return kb_search in " ".join(str(f) for f in fields).lower()

    # --- Section 1: Filter Categories ---
    st.markdown("### 1. Filter Categories (How the Funnel Works)")
    categories_data = [
        ("Scope", "Exchanges, Approved Industries, Name Keyword",
         "Defines your hunting ground (NASDAQ/NYSE or NSE common stocks inside your 11 deep-tech sectors). Removes ETFs, OTC names, and unrelated industries."),
        ("Liquidity", "Price Range, 10-Day Avg Volume, Market Cap",
         "Measures how easily you can enter and exit without slippage. Removes illiquid penny stocks and wide bid-ask spreads."),
        ("Momentum", "Relative Volume (RVOL), Day % Change, Change From Open",
         "Spots unusual institutional activity today. Requiring RVOL 1.5x+ keeps stocks actively in play rather than drifting quietly."),
        ("Volatility", "1-Year Beta, Daily Volatility (Volatility.D)",
         "Filters out sluggish stocks that move too little intraday to clear brokerage fees and reach realistic profit targets."),
        ("Technical", "VWAP, EMA20 vs EMA50, MACD, ADX, RSI (14)",
         "Confirms buyer/seller control, verifies a real trend (ADX), and caps RSI to avoid chasing exhausted vertical spikes."),
        ("Valuation", "P/E Ratio (TTM)",
         "Used in Preset 5 to keep profitable, reasonably valued companies (P/E 5–45) and filter out speculative loss-making whipsaws."),
        ("Pre-Market", "Pre-Market % Change & Volume (Preset 6)",
         "Tracks US equity gaps and volume before the 9:30 AM ET opening bell to catch overnight earnings or contract catalysts."),
        ("Direction", "Unrestricted Bias (Preset 4)",
         "Leaves direction open so the High-Beta Scalper surfaces the fastest-moving stocks whether surging up or breaking down."),
    ]
    shown_cats = [c for c in categories_data if matches_search(*c)]
    if shown_cats:
        for title, filters_inc, desc_txt in shown_cats:
            st.markdown(
                f"""
                <div class="kb-card">
                    <div class="kb-title">{html.escape(title)}</div>
                    <div class="kb-meta"><b>Includes:</b> {html.escape(filters_inc)}</div>
                    <div class="kb-body">{html.escape(desc_txt)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.caption("No matching filter categories.")

    # --- Section 2: Strategy Presets ---
    st.markdown("### 2. Strategy Presets (Which One to Use)")
    presets_data = [
        ("2. VWAP Trend Breakout (Best Buy)", "Long • Mid-morning to afternoon • Best with 15-min delay",
         "Confirms an established institutional uptrend (above VWAP, EMA20 > EMA50, bullish MACD, ADX 22+, RVOL 1.5x+) that often persists for hours."),
        ("5. Quality Liquid Momentum (Safest Buy)", "Long • All day • Safest / Beginner-friendly",
         "Adds profitable P/E (5–45) and larger market-cap floors to keep calmer, liquid leaders with lower whipsaw risk."),
        ("1. Opening Momentum (Gap & Go Long)", "Long • First 60 mins • Verify live broker quotes first",
         "Targets early movers up +2% to +12% pushing above open on RVOL 1.8x+ and Beta 1.2+. Fast-moving; risky on delayed data alone."),
        ("3. Intraday Breakdown (Short)", "Short • After first 15 mins • Stick to NSE F&O in India",
         "Finds weak stocks down -1.5%+ trading below VWAP and EMA20 with bearish MACD and heavy selling volume."),
        ("4. High-Beta Scalper (Fast Movers)", "Long or Short • High-volatility sessions • Live chart essential",
         "Surfaces ultra-liquid stocks with 2x avg volume, RVOL 2.0x+, Beta 1.5+, 3%+ daily volatility, and ADX 25+."),
        ("0. Top Performers (Liquidity Only)", "Any direction • Works anytime (including weekends)",
         "Applies only liquidity and your 11 approved sectors, ranking all active movers purely by performance."),
        ("6. US Pre-Market Gappers", "Watchlist prep • 8:30–9:30 AM ET (US Only)",
         "Lists NASDAQ/NYSE stocks gapping over +2% pre-market on 50,000+ shares before the opening bell."),
    ]
    shown_presets = [p for p in presets_data if matches_search(*p)]
    if shown_presets:
        for title, meta, desc_txt in shown_presets:
            with st.expander(title, expanded=bool(kb_search)):
                st.caption(meta)
                st.write(desc_txt)
    else:
        st.caption("No matching presets.")

    # --- Section 3: Key Metrics Glossary ---
    st.markdown("### 3. P/E Ratio, Beta, Alpha & Technical Metrics")
    st.info(
        "**How P/E, Beta & Alpha work here:** Beta actively filters in Presets 1, 3, and 4 (and displays on all scans). "
        "P/E filters only in Preset 5 (5–45) so early-stage Quantum, Space, Drone, and Robotics stocks aren't hidden in Presets 1–4. "
        "Traditional Alpha isn't a native intraday TradingView field; intraday traders compare Stock Day % against SPY/QQQ or Nifty 50 instead."
    )

    glossary_data = [
        ("RVOL (Relative Volume)", "Momentum",
         "Today's volume divided by 10-day average volume. 1.5x+ means 50% more activity than usual; 2.0x+ signals strong institutional flow."),
        ("VWAP & Dist VWAP %", "Technical",
         "Volume-Weighted Average Price. Above VWAP = buyers in control. Aim for Dist VWAP % between 0.0% and +1.5%; above +3% carries pullback risk."),
        ("Beta (1-Year)", "Volatility",
         "Volatility vs. overall market (Market = 1.0). Beta 1.2–2.5 provides enough intraday range to hit day-trading targets."),
        ("P/E Ratio (TTM)", "Valuation",
         "Price divided by trailing 12-month earnings. 5–45 signals profitable value (Preset 5); blank/negative is normal for early-stage deep-tech firms."),
        ("Alpha (Intraday Relative Strength)", "Benchmark",
         "Stock Day % minus SPY/Nifty 50 Day %. A stock green on a red index day shows strong institutional accumulation."),
        ("ATR % (14-Day)", "Volatility",
         "Average daily high-to-low range as a % of price. 2.0%+ (India) or 2.5%+ (US) ensures enough daily range to cover costs."),
        ("EMA20 & EMA50", "Technical",
         "Exponential Moving Averages. EMA20 above EMA50 confirms a structured uptrend; price holding above EMA20 shows buyer demand."),
        ("MACD vs. Signal", "Technical",
         "Momentum oscillator. MACD above Signal confirms bullish momentum acceleration; below Signal confirms bearish pressure."),
        ("ADX (Trend Strength)", "Technical",
         "Measures trend strength (0–100) regardless of direction. Below 20 = choppy sideways; 22–25+ confirms a real directional trend."),
        ("RSI (14)", "Technical",
         "Momentum speed (0–100). 55–72 = healthy upward momentum without extreme exhaustion; 25–45 = bearish downward pressure."),
    ]
    shown_glossary = [g for g in glossary_data if matches_search(*g)]
    if shown_glossary:
        for term, cat, desc_txt in shown_glossary:
            st.markdown(
                f"""
                <div class="kb-card">
                    <div class="kb-title">{html.escape(term)}</div>
                    <div class="kb-meta">Category: <b>{html.escape(cat)}</b></div>
                    <div class="kb-body">{html.escape(desc_txt)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.caption("No matching metrics.")

    # --- Section 4: Data Delay & Buying Checklist ---
    st.markdown("### 4. Data Delay & Pre-Buy Checklist")
    st.warning(
        "**~15-Minute Free Data Delay:** Free TradingView scanner data for both NSE India and US primary exchanges is delayed by ~15 minutes. "
        "Use this app to shortlist 3–5 strong stocks, then verify 0-second live quotes inside your broker app before buying."
    )
    st.success(
        "**3-Step Pre-Buy Check on Live Broker Chart:**\n"
        "1. **Check VWAP slope & distance:** Confirm price is above a rising VWAP (ideally 0% to +1.5% Dist VWAP).\n"
        "2. **Avoid chasing spikes:** Wait for a light-volume pullback to VWAP/EMA or a clean consolidation breakout.\n"
        "3. **Set stop-loss first:** Define your invalidation price (e.g., close below VWAP) and calculate share size from your max trade risk."
    )