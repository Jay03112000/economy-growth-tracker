import html
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from pipelines.world_bank import get_indicator_data, get_latest_indicator


st.set_page_config(
    page_title="Economy Growth Tracker",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

COUNTRIES = {
    "United States": "USA", "China": "CHN", "Germany": "DEU", "Japan": "JPN",
    "India": "IND", "United Kingdom": "GBR", "France": "FRA", "Italy": "ITA",
    "Brazil": "BRA", "Canada": "CAN", "Russia": "RUS", "Mexico": "MEX",
    "Australia": "AUS", "South Korea": "KOR", "Spain": "ESP", "Indonesia": "IDN",
    "Netherlands": "NLD", "Türkiye": "TUR", "Saudi Arabia": "SAU",
    "Switzerland": "CHE", "Poland": "POL", "Belgium": "BEL", "Sweden": "SWE",
    "Ireland": "IRL", "Argentina": "ARG", "Thailand": "THA", "Austria": "AUT",
    "United Arab Emirates": "ARE", "Singapore": "SGP", "Israel": "ISR",
    "Norway": "NOR", "Philippines": "PHL", "Vietnam": "VNM", "Bangladesh": "BGD",
    "Malaysia": "MYS", "Denmark": "DNK", "South Africa": "ZAF", "Colombia": "COL",
    "Romania": "ROU", "Pakistan": "PAK", "Czechia": "CZE", "Chile": "CHL",
    "Finland": "FIN", "Portugal": "PRT", "Peru": "PER", "New Zealand": "NZL",
    "Kazakhstan": "KAZ", "Greece": "GRC", "Algeria": "DZA", "Hungary": "HUN",
}

COUNTRY_FLAGS = {
    "United States": "🇺🇸", "China": "🇨🇳", "Germany": "🇩🇪", "Japan": "🇯🇵",
    "India": "🇮🇳", "United Kingdom": "🇬🇧", "France": "🇫🇷", "Italy": "🇮🇹",
    "Brazil": "🇧🇷", "Canada": "🇨🇦", "Russia": "🇷🇺", "Mexico": "🇲🇽",
    "Australia": "🇦🇺", "South Korea": "🇰🇷", "Spain": "🇪🇸", "Indonesia": "🇮🇩",
    "Netherlands": "🇳🇱", "Türkiye": "🇹🇷", "Saudi Arabia": "🇸🇦",
    "Switzerland": "🇨🇭", "Poland": "🇵🇱", "Belgium": "🇧🇪", "Sweden": "🇸🇪",
    "Ireland": "🇮🇪", "Argentina": "🇦🇷", "Thailand": "🇹🇭", "Austria": "🇦🇹",
    "United Arab Emirates": "🇦🇪", "Singapore": "🇸🇬", "Israel": "🇮🇱",
    "Norway": "🇳🇴", "Philippines": "🇵🇭", "Vietnam": "🇻🇳", "Bangladesh": "🇧🇩",
    "Malaysia": "🇲🇾", "Denmark": "🇩🇰", "South Africa": "🇿🇦", "Colombia": "🇨🇴",
    "Romania": "🇷🇴", "Pakistan": "🇵🇰", "Czechia": "🇨🇿", "Chile": "🇨🇱",
    "Finland": "🇫🇮", "Portugal": "🇵🇹", "Peru": "🇵🇪", "New Zealand": "🇳🇿",
    "Kazakhstan": "🇰🇿", "Greece": "🇬🇷", "Algeria": "🇩🇿", "Hungary": "🇭🇺",
}

INDICATORS = {
    "GDP Growth": "NY.GDP.MKTP.KD.ZG",
    "Inflation": "FP.CPI.TOTL.ZG",
    "Unemployment": "SL.UEM.TOTL.ZS",
    "Population": "SP.POP.TOTL",
    "GDP Per Capita": "NY.GDP.PCAP.CD",
    "Agriculture": "NV.AGR.TOTL.ZS",
    "Industry": "NV.IND.TOTL.ZS",
    "Services": "NV.SRV.TOTL.ZS",
}


@st.cache_data(ttl=60 * 60 * 24, show_spinner=False)
def load_latest_indicator(country_code: str, indicator_code: str):
    return get_latest_indicator(
        country_code=country_code,
        indicator_code=indicator_code,
    )


@st.cache_data(ttl=60 * 60 * 24, show_spinner=False)
def load_historical_indicator(
    country_code: str,
    indicator_code: str,
    start_year: int,
    end_year: int,
):
    return get_indicator_data(
        country_code=country_code,
        indicator_code=indicator_code,
        start_year=start_year,
        end_year=end_year,
    )


def value_of(data: dict[str, Any] | None) -> float | None:
    return None if not data else data.get("value")


def format_percentage(data: dict[str, Any] | None) -> str:
    value = value_of(data)
    return "N/A" if value is None else f"{value:.1f}%"


def format_population(data: dict[str, Any] | None) -> str:
    value = value_of(data)
    if value is None:
        return "N/A"
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    return f"{value:,.0f}"


def format_currency(data: dict[str, Any] | None) -> str:
    value = value_of(data)
    return "N/A" if value is None else f"${value:,.0f}"


def get_data_year(data: dict[str, Any] | None) -> str:
    return "Year unavailable" if not data else f"{data.get('year', 'N/A')} data"


def get_growth_status(data):
    value = value_of(data)
    if value is None:
        return "Unavailable", "No recent GDP growth data is available.", "neutral"
    if value < 0:
        return "Contracting", "The economy became smaller in the latest reported year.", "bad"
    if value < 1:
        return "Weak", "The economy is growing, but the pace is slow.", "warn"
    if value < 3:
        return "Moderate", "The economy is growing at a moderate rate.", "good"
    if value < 6:
        return "Strong", "The economy is growing at a strong rate.", "great"
    return "Very Strong", "The economy is growing very quickly.", "great"


def get_inflation_status(data):
    value = value_of(data)
    if value is None:
        return "Unavailable", "No recent inflation data is available.", "neutral"
    if value < 0:
        return "Deflation", "Average prices are falling.", "warn"
    if value < 1:
        return "Very Low", "Inflation is very low.", "good"
    if value <= 3:
        return "Stable", "Inflation is within a manageable range.", "great"
    if value <= 6:
        return "Elevated", "Prices are rising faster than normal.", "warn"
    return "High", "Inflation is creating significant price pressure.", "bad"


def get_unemployment_status(data):
    value = value_of(data)
    if value is None:
        return "Unavailable", "No recent unemployment data is available.", "neutral"
    if value < 4:
        return "Very Low", "Unemployment is very low.", "great"
    if value < 6:
        return "Healthy", "Unemployment is within a relatively healthy range.", "good"
    if value < 9:
        return "Elevated", "Unemployment is moderately high.", "warn"
    return "High", "Unemployment is high.", "bad"


def calculate_health_score(gdp_growth, inflation, unemployment):
    if not gdp_growth or not inflation or not unemployment:
        return None
    g = gdp_growth["value"]
    i = inflation["value"]
    u = unemployment["value"]
    score = 0
    score += 0 if g < 0 else 10 if g < 1 else 25 if g < 3 else 40 if g < 6 else 30
    score += 30 if 1 <= i <= 3 else 20 if 0 <= i < 1 else 18 if 3 < i <= 6 else 8 if 6 < i <= 10 else 0
    score += 30 if u < 4 else 25 if u < 6 else 15 if u < 9 else 5
    return score


def get_health_label(score):
    if score is None:
        return "Unavailable"
    if score >= 80:
        return "Very Strong"
    if score >= 65:
        return "Strong"
    if score >= 50:
        return "Moderate"
    if score >= 35:
        return "Weak"
    return "Very Weak"


def calculate_risk_score(gdp_growth, inflation, unemployment):
    if not gdp_growth or not inflation or not unemployment:
        return None
    g = gdp_growth["value"]
    i = inflation["value"]
    u = unemployment["value"]
    risk = 40 if g < 0 else 25 if g < 1 else 12 if g < 3 else 5
    risk += 20 if i < 0 else 5 if i <= 3 else 15 if i <= 6 else 25 if i <= 10 else 30
    risk += 5 if u < 4 else 10 if u < 6 else 20 if u < 9 else 30
    return risk


def get_risk_label(score):
    if score is None:
        return "Unavailable"
    if score < 20:
        return "Very Low"
    if score < 40:
        return "Low"
    if score < 60:
        return "Moderate"
    if score < 80:
        return "High"
    return "Very High"


def create_economy_summary(country_name, gdp_growth, inflation, unemployment, growth_status,
                           inflation_status, unemployment_status, health_score, health_label):
    if not all([gdp_growth, inflation, unemployment]) or health_score is None:
        return f"Some economic data is unavailable for {country_name}."
    return (
        f"{country_name} has {growth_status.lower()} growth at {gdp_growth['value']:.1f}%, "
        f"{inflation_status.lower()} inflation at {inflation['value']:.1f}%, and a "
        f"{unemployment_status.lower()} unemployment rate of {unemployment['value']:.1f}%. "
        f"Its overall health score is {health_score}/100 — {health_label.lower()}."
    )


def get_strengths_and_risks(gdp_growth, inflation, unemployment, health_score):
    strengths, risks = [], []
    if gdp_growth:
        if gdp_growth["value"] >= 3:
            strengths.append("Strong economic growth")
        elif gdp_growth["value"] < 1:
            risks.append("Weak economic growth")
    if inflation:
        if 1 <= inflation["value"] <= 3:
            strengths.append("Stable inflation")
        elif inflation["value"] > 6:
            risks.append("High inflation pressure")
        elif inflation["value"] < 0:
            risks.append("Deflation risk")
    if unemployment:
        if unemployment["value"] < 6:
            strengths.append("Healthy labour market")
        elif unemployment["value"] >= 9:
            risks.append("High unemployment")
    if health_score is not None:
        if health_score >= 65:
            strengths.append("Strong overall economic health")
        elif health_score < 50:
            risks.append("Weak overall economic health")
    return strengths or ["No clear strength signal yet"], risks or ["No major risk signal detected"]


def make_gauge(value: int | None, title: str, subtitle: str, reverse: bool = False):
    display = 0 if value is None else value
    bar_color = "#ff7a8a" if reverse and display >= 60 else "#f5b942" if reverse and display >= 40 else "#33d6a6"
    if not reverse:
        bar_color = "#33d6a6" if display >= 65 else "#f5b942" if display >= 45 else "#ff7a8a"
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=display,
        number={"suffix": "/100", "font": {"size": 38, "color": "#f7fbff"}},
        title={"text": f"<b>{title}</b><br><span style='font-size:13px;color:#8fa5bf'>{subtitle}</span>", "font": {"size": 18, "color": "#f7fbff"}},
        gauge={
            "axis": {"range": [0, 100], "visible": False},
            "bar": {"color": bar_color, "thickness": 0.28},
            "bgcolor": "rgba(255,255,255,0.07)",
            "borderwidth": 0,
        },
    ))
    fig.update_layout(
        height=250,
        margin=dict(l=25, r=25, t=70, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Manrope, sans-serif"},
    )
    return fig


def metric_card(icon: str, label: str, value: str, status: str, tone: str, year: str):
    safe = [html.escape(str(x)) for x in (icon, label, value, status, year)]
    return f"""
    <div class="metric-card">
      <div class="metric-top"><span class="metric-icon">{safe[0]}</span><span class="year-chip">{safe[4]}</span></div>
      <div class="metric-label">{safe[1]}</div>
      <div class="metric-value">{safe[2]}</div>
      <div class="status-pill {tone}"><span></span>{safe[3]}</div>
    </div>
    """


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--bg:#06101f;--panel:#0c1a2e;--text:#eff6ff;--muted:#8fa5bf;--line:rgba(148,163,184,.15);--cyan:#35d3ff;--violet:#7c69ff;--green:#33d6a6;}
html,body,[class*="css"]{font-family:"Manrope",sans-serif}
.stApp,[data-testid="stAppViewContainer"]{background:
radial-gradient(circle at 8% 4%,rgba(53,211,255,.11),transparent 22%),
radial-gradient(circle at 88% 8%,rgba(124,105,255,.14),transparent 24%),
linear-gradient(180deg,#07111f 0%,#050b16 100%)!important;color:var(--text)}
[data-testid="stMainBlockContainer"]{max-width:1500px;padding:1.3rem 2.2rem 5rem}
#MainMenu,footer{visibility:hidden}[data-testid="stHeader"]{background:transparent}
h1,h2,h3,h4{font-family:"Space Grotesk",sans-serif;color:var(--text)!important;letter-spacing:-.035em}
p,li,label,[data-testid="stCaptionContainer"]{color:var(--muted)}
.hero{position:relative;overflow:hidden;display:grid;grid-template-columns:1.5fr .7fr;align-items:center;min-height:260px;padding:2.1rem 2.2rem;margin-bottom:1.3rem;border:1px solid var(--line);border-radius:30px;background:linear-gradient(135deg,rgba(16,37,66,.96),rgba(7,19,37,.94));box-shadow:0 28px 80px rgba(0,0,0,.35)}
.hero:before{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 30%,rgba(53,211,255,.06),transparent 60%);transform:translateX(-100%);animation:sweep 7s infinite}@keyframes sweep{55%,100%{transform:translateX(100%)}}
.eyebrow{display:inline-flex;gap:.55rem;align-items:center;padding:.42rem .72rem;border-radius:999px;background:rgba(53,211,255,.08);border:1px solid rgba(53,211,255,.2);color:#aeeeff;font-size:.78rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.hero h1{font-size:clamp(2.2rem,4.5vw,4.3rem)!important;line-height:.98;margin:.9rem 0 .9rem;max-width:850px}.gradient-text{background:linear-gradient(90deg,#fff,#76e5ff 55%,#9e93ff);-webkit-background-clip:text;color:transparent}.hero-copy{max-width:690px;font-size:1.02rem;line-height:1.75}.orb-wrap{display:flex;justify-content:center;perspective:900px}.orb{width:190px;height:190px;border-radius:50%;position:relative;background:radial-gradient(circle at 34% 28%,#95f6ff 0 4%,#24cce3 12%,#1a6bc6 38%,#182454 68%,#070d1b 100%);box-shadow:inset -28px -20px 50px rgba(0,0,0,.45),0 0 60px rgba(53,211,255,.22),0 35px 55px rgba(0,0,0,.35);animation:float 5s ease-in-out infinite}.orb:before,.orb:after{content:"";position:absolute;inset:-14px;border:1px solid rgba(53,211,255,.24);border-radius:50%;transform:rotateX(68deg)}.orb:after{inset:-28px;border-color:rgba(124,105,255,.2);transform:rotateY(68deg)}@keyframes float{50%{transform:translateY(-10px) rotate(3deg)}}
.control-shell{padding:1.05rem 1.2rem .35rem;border:1px solid var(--line);border-radius:22px;background:rgba(12,26,46,.75);backdrop-filter:blur(14px);margin-bottom:1.5rem}
div[data-baseweb="select"]>div{min-height:52px;background:#0b1a2f!important;border:1px solid rgba(148,163,184,.18);border-radius:14px;color:white!important}div[data-baseweb="select"] span{color:#eff6ff!important}[data-testid="stWidgetLabel"] p{color:#9fb2c8!important;font-weight:700}
.section-head{display:flex;align-items:end;justify-content:space-between;margin:2rem 0 1rem}.section-kicker{color:#5bddff;font-size:.75rem;text-transform:uppercase;letter-spacing:.12em;font-weight:800}.section-title{font-family:"Space Grotesk";font-size:1.7rem;font-weight:700;color:#f6fbff}.section-note{font-size:.88rem;color:#7f94ad}
.metric-card{min-height:185px;padding:1.2rem;border-radius:22px;background:linear-gradient(145deg,rgba(18,39,68,.96),rgba(9,22,41,.96));border:1px solid rgba(148,163,184,.14);box-shadow:0 20px 45px rgba(0,0,0,.22);transition:.25s ease;position:relative;overflow:hidden}.metric-card:after{content:"";position:absolute;width:120px;height:120px;border-radius:50%;right:-35px;top:-45px;background:radial-gradient(circle,rgba(53,211,255,.12),transparent 70%)}.metric-card:hover{transform:translateY(-5px) rotateX(1deg);border-color:rgba(53,211,255,.35);box-shadow:0 24px 58px rgba(0,0,0,.32),0 0 30px rgba(53,211,255,.06)}.metric-top{display:flex;justify-content:space-between}.metric-icon{font-size:1.25rem}.year-chip{font-size:.68rem;color:#8ea3bb;border:1px solid var(--line);border-radius:999px;padding:.28rem .5rem}.metric-label{margin-top:1rem;color:#8fa5bf;font-size:.82rem;font-weight:700}.metric-value{font-family:"Space Grotesk";font-size:2.15rem;font-weight:700;color:white;margin:.18rem 0 .8rem}.status-pill{display:inline-flex;align-items:center;gap:.45rem;border-radius:999px;padding:.34rem .62rem;font-size:.72rem;font-weight:800}.status-pill span{width:7px;height:7px;border-radius:50%;background:currentColor}.great,.good{color:#6af0c3;background:rgba(51,214,166,.1)}.warn{color:#ffd36a;background:rgba(245,185,66,.11)}.bad{color:#ff8b9a;background:rgba(255,122,138,.1)}.neutral{color:#aebbd0;background:rgba(174,187,208,.1)}
.insight{padding:1.25rem 1.35rem;border-radius:20px;background:linear-gradient(135deg,rgba(19,52,88,.8),rgba(12,28,49,.88));border:1px solid rgba(53,211,255,.16);color:#dcecff;line-height:1.75;box-shadow:inset 4px 0 0 #35d3ff}.insight strong{color:#fff}
.list-card{min-height:180px;padding:1.15rem 1.2rem;border-radius:20px;border:1px solid var(--line);background:rgba(12,26,46,.8)}.list-card h4{margin:0 0 .75rem}.signal{padding:.7rem .75rem;margin:.5rem 0;border-radius:12px;background:rgba(255,255,255,.035);color:#c9d6e6}.signal.good{border-left:3px solid #33d6a6}.signal.risk{border-left:3px solid #ff9a6e}
div[data-testid="stPlotlyChart"]{border:1px solid var(--line);border-radius:24px;background:linear-gradient(145deg,rgba(13,29,52,.95),rgba(8,19,36,.95));padding:.7rem;box-shadow:0 20px 48px rgba(0,0,0,.2)}
/* Dark select controls and dropdown menu */
div[data-baseweb="select"]>div{background:linear-gradient(145deg,#102440,#0a172a)!important;border:1px solid rgba(53,211,255,.22)!important;color:#eff6ff!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.03)}
div[data-baseweb="select"]>div:hover{border-color:rgba(53,211,255,.55)!important;box-shadow:0 0 0 3px rgba(53,211,255,.08)}
div[data-baseweb="select"] svg{fill:#9fdff0!important}
div[data-baseweb="popover"] ul{background:#0b1a2f!important;border:1px solid rgba(53,211,255,.18)!important}
div[data-baseweb="popover"] li{background:#0b1a2f!important;color:#eaf5ff!important}
div[data-baseweb="popover"] li:hover{background:#142b49!important}
div[data-baseweb="popover"] li[aria-selected="true"]{background:#17395d!important}
/* Custom comparison table */
.compare-card{overflow:hidden;border:1px solid rgba(53,211,255,.18);border-radius:22px;background:linear-gradient(145deg,rgba(14,31,55,.98),rgba(7,18,34,.98));box-shadow:0 22px 55px rgba(0,0,0,.25)}
.compare-table{width:100%;border-collapse:collapse;font-size:.9rem}
.compare-table th{padding:1rem 1.05rem;text-align:left;color:#b7cbe1;background:rgba(53,211,255,.07);border-bottom:1px solid rgba(148,163,184,.15);font-weight:800}
.compare-table td{padding:.92rem 1.05rem;color:#e7f1fb;border-bottom:1px solid rgba(148,163,184,.10)}
.compare-table tr:last-child td{border-bottom:0}.compare-table tr:hover td{background:rgba(53,211,255,.035)}
.country-head{display:flex;align-items:center;gap:.55rem}.country-flag{font-size:1.35rem}.indicator-name{color:#9fb2c8!important;font-weight:700}
.footer-note{text-align:center;color:#6f8299;font-size:.78rem;padding-top:2rem}
@media(max-width:850px){[data-testid="stMainBlockContainer"]{padding:1rem}.hero{grid-template-columns:1fr}.orb-wrap{display:none}.hero h1{font-size:2.4rem!important}.metric-card{min-height:160px}}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero">
  <div>
    <div class="eyebrow">✦ Global Economic Intelligence</div>
    <h1>See the world economy in <span class="gradient-text">one intelligent view.</span></h1>
    <div class="hero-copy">Explore growth, inflation, jobs, economic health and structural trends through a dashboard designed for clarity—not complexity.</div>
  </div>
  <div class="orb-wrap"><div class="orb"></div></div>
</div>
""",
    unsafe_allow_html=True,
)

country_options = sorted(COUNTRIES)
st.markdown('<div class="control-shell">', unsafe_allow_html=True)
select_col, compare_col = st.columns(2)
with select_col:
    country_name = st.selectbox(
        "Explore a country",
        country_options,
        index=country_options.index("United States"),
        format_func=lambda name: f"{COUNTRY_FLAGS.get(name, '🌐')}  {name}",
    )
with compare_col:
    comparison_options = ["No comparison"] + [c for c in country_options if c != country_name]
    comparison_country_name = st.selectbox(
        "Compare against",
        comparison_options,
        format_func=lambda name: "—  No comparison" if name == "No comparison" else f"{COUNTRY_FLAGS.get(name, '🌐')}  {name}",
    )
st.markdown('</div>', unsafe_allow_html=True)

country_code = COUNTRIES[country_name]
comparison_country_code = None if comparison_country_name == "No comparison" else COUNTRIES[comparison_country_name]

with st.spinner("Assembling the latest economic picture..."):
    gdp_growth = load_latest_indicator(country_code, INDICATORS["GDP Growth"])
    inflation = load_latest_indicator(country_code, INDICATORS["Inflation"])
    unemployment = load_latest_indicator(country_code, INDICATORS["Unemployment"])
    population = load_latest_indicator(country_code, INDICATORS["Population"])
    gdp_per_capita = load_latest_indicator(country_code, INDICATORS["GDP Per Capita"])
    agriculture = load_latest_indicator(country_code, INDICATORS["Agriculture"])
    industry = load_latest_indicator(country_code, INDICATORS["Industry"])
    services = load_latest_indicator(country_code, INDICATORS["Services"])
    gdp_growth_history = load_historical_indicator(country_code, INDICATORS["GDP Growth"], 2000, 2025)

    comparison_gdp_growth = comparison_inflation = comparison_unemployment = comparison_gdp_per_capita = None
    if comparison_country_code:
        comparison_gdp_growth = load_latest_indicator(comparison_country_code, INDICATORS["GDP Growth"])
        comparison_inflation = load_latest_indicator(comparison_country_code, INDICATORS["Inflation"])
        comparison_unemployment = load_latest_indicator(comparison_country_code, INDICATORS["Unemployment"])
        comparison_gdp_per_capita = load_latest_indicator(comparison_country_code, INDICATORS["GDP Per Capita"])


growth_status, growth_explanation, growth_tone = get_growth_status(gdp_growth)
inflation_status, inflation_explanation, inflation_tone = get_inflation_status(inflation)
unemployment_status, unemployment_explanation, unemployment_tone = get_unemployment_status(unemployment)
health_score = calculate_health_score(gdp_growth, inflation, unemployment)
health_label = get_health_label(health_score)
risk_score = calculate_risk_score(gdp_growth, inflation, unemployment)
risk_label = get_risk_label(risk_score)
summary = create_economy_summary(country_name, gdp_growth, inflation, unemployment,
                                 growth_status, inflation_status, unemployment_status,
                                 health_score, health_label)
strengths, risks = get_strengths_and_risks(gdp_growth, inflation, unemployment, health_score)

st.markdown(
    f'<div class="section-head"><div><div class="section-kicker">Live country profile</div>'
    f'<div class="section-title">{COUNTRY_FLAGS.get(country_name, "🌐")} {html.escape(country_name)} economic snapshot</div></div>'
    f'<div class="section-note">Latest available World Bank observations</div></div>',
    unsafe_allow_html=True,
)

metric_specs = [
    ("↗", "GDP Growth", format_percentage(gdp_growth), growth_status, growth_tone, get_data_year(gdp_growth)),
    ("◎", "Inflation", format_percentage(inflation), inflation_status, inflation_tone, get_data_year(inflation)),
    ("◌", "Unemployment", format_percentage(unemployment), unemployment_status, unemployment_tone, get_data_year(unemployment)),
    ("◉", "Population", format_population(population), "Population base", "neutral", get_data_year(population)),
    ("◇", "GDP Per Capita", format_currency(gdp_per_capita), "Income signal", "neutral", get_data_year(gdp_per_capita)),
]
cols = st.columns(5)
for col, spec in zip(cols, metric_specs):
    with col:
        st.markdown(metric_card(*spec), unsafe_allow_html=True)

st.markdown('<div class="section-head"><div><div class="section-kicker">AI-style interpretation</div><div class="section-title">Economic brief</div></div></div>', unsafe_allow_html=True)
st.markdown(f'<div class="insight"><strong>Signal:</strong> {html.escape(summary)}</div>', unsafe_allow_html=True)

left, right = st.columns([1.25, 1])
with left:
    st.markdown('<div class="section-head"><div><div class="section-kicker">Economic structure</div><div class="section-title">What powers the economy</div></div></div>', unsafe_allow_html=True)
    sector_df = pd.DataFrame([
        {"Sector": "Agriculture", "Share": value_of(agriculture)},
        {"Sector": "Industry", "Share": value_of(industry)},
        {"Sector": "Services", "Share": value_of(services)},
    ]).dropna()
    if not sector_df.empty:
        sector_df = sector_df.sort_values("Share", ascending=True)
        sector_chart = px.bar(sector_df, x="Share", y="Sector", orientation="h", text="Share")
        sector_chart.update_traces(
            marker=dict(color=["#7367f0", "#35d3ff", "#33d6a6"][: len(sector_df)]),
            texttemplate="%{text:.1f}%", textposition="outside",
            hovertemplate="<b>%{y}</b><br>%{x:.1f}% of GDP<extra></extra>",
        )
        sector_chart.update_layout(
            height=410, showlegend=False, margin=dict(l=20, r=40, t=20, b=20),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9fb2c8", family="Manrope"),
            xaxis=dict(title="Share of GDP (%)", gridcolor="rgba(148,163,184,.10)", zeroline=False),
            yaxis=dict(title="", gridcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(sector_chart, use_container_width=True, config={"displayModeBar": False})
    else:
        st.warning("Sector composition data is unavailable.")

with right:
    st.markdown('<div class="section-head"><div><div class="section-kicker">Composite signals</div><div class="section-title">Health and risk</div></div></div>', unsafe_allow_html=True)
    st.plotly_chart(make_gauge(health_score, "Economic Health", health_label), use_container_width=True, config={"displayModeBar": False})
    st.plotly_chart(make_gauge(risk_score, "Economic Risk", risk_label, reverse=True), use_container_width=True, config={"displayModeBar": False})

st.markdown('<div class="section-head"><div><div class="section-kicker">Decision lens</div><div class="section-title">Strengths and watchpoints</div></div></div>', unsafe_allow_html=True)
strength_col, risk_col = st.columns(2)
with strength_col:
    items = ''.join(f'<div class="signal good">✓ {html.escape(item)}</div>' for item in strengths)
    st.markdown(f'<div class="list-card"><h4>Momentum</h4>{items}</div>', unsafe_allow_html=True)
with risk_col:
    items = ''.join(f'<div class="signal risk">△ {html.escape(item)}</div>' for item in risks)
    st.markdown(f'<div class="list-card"><h4>Watchlist</h4>{items}</div>', unsafe_allow_html=True)

st.markdown('<div class="section-head"><div><div class="section-kicker">Long-term trajectory</div><div class="section-title">GDP growth history</div></div></div>', unsafe_allow_html=True)
growth_df = pd.DataFrame(gdp_growth_history or [])
if not growth_df.empty:
    growth_df = growth_df.sort_values("year")
    growth_chart = px.area(growth_df, x="year", y="value", markers=True)
    growth_chart.update_traces(
        line=dict(color="#35d3ff", width=3),
        fillcolor="rgba(53,211,255,.10)",
        marker=dict(size=6, color="#8cecff"),
        hovertemplate="<b>%{x}</b><br>Growth: %{y:.1f}%<extra></extra>",
    )
    growth_chart.add_hline(y=0, line_dash="dash", line_color="rgba(255,255,255,.35)")
    growth_chart.update_layout(
        height=430, margin=dict(l=20, r=20, t=20, b=20), hovermode="x unified",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#9fb2c8", family="Manrope"),
        xaxis=dict(title="Year", gridcolor="rgba(148,163,184,.08)"),
        yaxis=dict(title="Annual GDP growth (%)", gridcolor="rgba(148,163,184,.10)"),
    )
    st.plotly_chart(growth_chart, use_container_width=True, config={"displayModeBar": False})
    avg = growth_df["value"].mean()
    high = growth_df.loc[growth_df["value"].idxmax()]
    low = growth_df.loc[growth_df["value"].idxmin()]
    stats = st.columns(3)
    for col, spec in zip(stats, [
        ("≈", "Average Growth", f"{avg:.1f}%", "Historical mean", "neutral", f"{growth_df['year'].min()}–{growth_df['year'].max()}"),
        ("↑", "Highest Growth", f"{high['value']:.1f}%", "Peak year", "great", str(int(high["year"]))),
        ("↓", "Lowest Growth", f"{low['value']:.1f}%", "Weakest year", "bad", str(int(low["year"]))),
    ]):
        with col:
            st.markdown(metric_card(*spec), unsafe_allow_html=True)
else:
    st.warning("Historical GDP growth data is unavailable.")

if comparison_country_code:
    st.markdown('<div class="section-head"><div><div class="section-kicker">Head-to-head</div><div class="section-title">Country comparison</div></div></div>', unsafe_allow_html=True)
    comp_health = calculate_health_score(comparison_gdp_growth, comparison_inflation, comparison_unemployment)
    comp_risk = calculate_risk_score(comparison_gdp_growth, comparison_inflation, comparison_unemployment)
    comparison_df = pd.DataFrame({
        "Indicator": ["GDP Growth", "Inflation", "Unemployment", "GDP Per Capita", "Health Score", "Risk Score"],
        country_name: [format_percentage(gdp_growth), format_percentage(inflation), format_percentage(unemployment), format_currency(gdp_per_capita), f"{health_score}/100" if health_score is not None else "N/A", f"{risk_score}/100" if risk_score is not None else "N/A"],
        comparison_country_name: [format_percentage(comparison_gdp_growth), format_percentage(comparison_inflation), format_percentage(comparison_unemployment), format_currency(comparison_gdp_per_capita), f"{comp_health}/100" if comp_health is not None else "N/A", f"{comp_risk}/100" if comp_risk is not None else "N/A"],
    })
    primary_flag = COUNTRY_FLAGS.get(country_name, "🌐")
    comparison_flag = COUNTRY_FLAGS.get(comparison_country_name, "🌐")
    rows_html = "".join(
        "<tr>"
        f"<td class='indicator-name'>{html.escape(str(row['Indicator']))}</td>"
        f"<td>{html.escape(str(row[country_name]))}</td>"
        f"<td>{html.escape(str(row[comparison_country_name]))}</td>"
        "</tr>"
        for _, row in comparison_df.iterrows()
    )
    table_html = f"""
    <div class="compare-card">
      <table class="compare-table">
        <thead>
          <tr>
            <th>Indicator</th>
            <th><div class="country-head"><span class="country-flag">{primary_flag}</span>{html.escape(country_name)}</div></th>
            <th><div class="country-head"><span class="country-flag">{comparison_flag}</span>{html.escape(comparison_country_name)}</div></th>
          </tr>
        </thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
    """
    st.markdown(table_html, unsafe_allow_html=True)

st.markdown('<div class="footer-note">World Bank Indicators API · Latest available year may differ by indicator · Scores are simplified analytical models</div>', unsafe_allow_html=True)
