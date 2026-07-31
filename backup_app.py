import pandas as pd                         # This turn API response into structured tables
import plotly.express as px                  # Create interactive charts
import streamlit as st

from pipelines.world_bank import (
    get_indicator_data,                     # Fetches historical data for a World Bank indicator 
    get_latest_indicator,                   # Fetches the latest available observation for a World Bank indicator
)


COUNTRIES = {
    "Canada": "CAN",
    "United States": "USA",
    "India": "IND",
    "Germany": "DEU",
    "Japan": "JPN",
}

# This is for Latest Data for Metric Card 
@st.cache_data(ttl=60 * 60 * 24)
def load_latest_indicator(
    country_code: str,
    indicator_code: str,
):
    """
    Retrieve and temporarily cache one World Bank indicator.

    The cache lasts for 24 hours.
    """

    return get_latest_indicator(
        country_code=country_code,
        indicator_code=indicator_code,
    )

# This is for Historical Data for Chart
@st.cache_data(ttl=60 * 60 * 24)
def load_historical_indicator(
    country_code: str,
    indicator_code: str,
    start_year: int,
    end_year: int,
):
    """Retrieve and cache historical World Bank indicator data."""

    return get_indicator_data(
        country_code=country_code,
        indicator_code=indicator_code,
        start_year=start_year,
        end_year=end_year,
    )


def format_percentage(data: dict | None) -> str:
    """Format an indicator as a percentage."""

    if data is None:
        return "Not available"

    return f"{data['value']:.1f}%"


def format_population(data: dict | None) -> str:
    """Format population using millions or billions."""

    if data is None:
        return "Not available"

    value = data["value"]

    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"

    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"

    return f"{value:,.0f}"


def format_currency(data: dict | None) -> str:
    """Format currency values using a dollar sign."""

    if data is None:
        return "Not available"

    return f"${data['value']:,.0f}"


def get_data_year(data: dict | None) -> str:
    """Return the observation year."""

    if data is None:
        return "Year unavailable"

    return f"Data year: {data['year']}"

INDICATORS = {
    "GDP Growth": "NY.GDP.MKTP.KD.ZG",
    "Inflation": "FP.CPI.TOTL.ZG",
    "Unemployment": "SL.UEM.TOTL.ZS",
    "Population": "SP.POP.TOTL",
    "GDP Per Capita": "NY.GDP.PCAP.CD",
}
from pipelines.world_bank import get_latest_indicator

# Configure the browser tab and overall page layout.
# This must appear before other Streamlit page elements.
st.set_page_config(
    page_title="Economy Growth Tracker",
    page_icon="🌍",
    layout="wide",
)


# Main page heading
st.title("🌍 Economy Growth Tracker")

# Small description below the heading
st.caption("Understand a country's economy through simple data and insights.")


# Country selector
country_name = st.selectbox(
    label="Select a country",
    options=list(COUNTRIES.keys()),
)

country_code = COUNTRIES[country_name]
with st.spinner("Loading the latest economic data..."):
    gdp_growth = load_latest_indicator(
        country_code,
        INDICATORS["GDP Growth"],
    )

    inflation = load_latest_indicator(
        country_code,
        INDICATORS["Inflation"],
    )

    unemployment = load_latest_indicator(
        country_code,
        INDICATORS["Unemployment"],
    )

    population = load_latest_indicator(
        country_code,
        INDICATORS["Population"],
    )

    gdp_per_capita = load_latest_indicator(
        country_code,
        INDICATORS["GDP Per Capita"],
    )

    gdp_growth_history = load_historical_indicator(
        country_code=country_code,
        indicator_code=INDICATORS["GDP Growth"],
        start_year=2000,
        end_year=2025,
    )


# Display the selected country's name
st.header(f"{country_name} Economic Snapshot")


# Create four equal-width columns
health_col, risk_col, growth_col, inflation_col = st.columns(4)


growth_col, inflation_col, jobs_col = st.columns(3)

with growth_col:
    st.metric(
        label="GDP Growth",
        value=format_percentage(gdp_growth),
        help=get_data_year(gdp_growth),
    )

with inflation_col:
    st.metric(
        label="Inflation",
        value=format_percentage(inflation),
        help=get_data_year(inflation),
    )

with jobs_col:
    st.metric(
        label="Unemployment",
        value=format_percentage(unemployment),
        help=get_data_year(unemployment),
    )


population_col, income_col = st.columns(2)

with population_col:
    st.metric(
        label="Population",
        value=format_population(population),
        help=get_data_year(population),
    )

with income_col:
    st.metric(
        label="GDP Per Capita",
        value=format_currency(gdp_per_capita),
        help=get_data_year(gdp_per_capita),
    )


st.divider()

st.subheader("GDP Growth History")

if gdp_growth_history:
    growth_df = pd.DataFrame(gdp_growth_history)
else:
    growth_df = pd.DataFrame()


if not growth_df.empty:
    average_growth = growth_df["value"].mean()

    highest_growth_row = growth_df.loc[
        growth_df["value"].idxmax()
    ]

    lowest_growth_row = growth_df.loc[
        growth_df["value"].idxmin()
    ]

    growth_chart = px.line(
        growth_df,
        x="year",
        y="value",
        markers=True,
        labels={
            "year": "Year",
            "value": "GDP Growth (%)",
        },
        title=f"{country_name} GDP Growth",
    )

    growth_chart.update_layout(
        xaxis_title="Year",
        yaxis_title="Annual GDP Growth (%)",
        hovermode="x unified",
    )

    growth_chart.add_hline(
        y=0,
        line_dash="dash",
        annotation_text="Zero growth",
        annotation_position="bottom right",
    )

    st.plotly_chart(
        growth_chart,
        use_container_width=True,
    )

    average_col, highest_col, lowest_col = st.columns(3)

    with average_col:
        st.metric(
            label="Average Growth",
            value=f"{average_growth:.1f}%",
            help=(
                f"Average annual GDP growth from "
                f"{growth_df['year'].min()} to "
                f"{growth_df['year'].max()}."
            ),
        )

    with highest_col:
        st.metric(
            label="Highest Growth",
            value=f"{highest_growth_row['value']:.1f}%",
            delta=str(int(highest_growth_row["year"])),
            delta_color="off",
        )

    with lowest_col:
        st.metric(
            label="Lowest Growth",
            value=f"{lowest_growth_row['value']:.1f}%",
            delta=str(int(lowest_growth_row["year"])),
            delta_color="off",
        )
else:
    st.warning(
        "Historical GDP growth data is not available "
        f"for {country_name}."
    )

# Explain that these are temporary values
st.caption(
    "Source: World Bank Indicators API. "
    "The latest available year may differ between indicators."
)


# Health meter
# st.subheader("Economic Health Meter")
# st.progress(82, text="82 out of 100 — Strong")


# Strengths and risks section
# strengths_col, risks_col = st.columns(2)

# with strengths_col:
#     st.subheader("Main Strengths")
#     st.success("Stable financial system")
#     st.success("High-income economy")
#     st.success("Diversified economic sectors")

# with risks_col:
#     st.subheader("Main Risks")
#     st.warning("Housing affordability")
#     st.warning("Trade-partner concentration")
#     st.warning("Population aging")