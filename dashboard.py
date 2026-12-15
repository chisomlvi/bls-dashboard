import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Configure the dashboard
st.set_page_config(
    page_title="U.S. Labor Statistics",
    page_icon="📊",
    layout="wide"
)

# Load the employment dataset
file_path = (
    Path(__file__).resolve().parent
    / "data"
    / "employment_data.csv"
)

df = pd.read_csv(file_path)
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values(["Indicator", "Date"])

# Define employment indicators
indicators = {
    "Nonfarm Payroll Employment": {
        "category": "National Employment",
        "population": "National",
        "unit": "Employment (Thousands)",
        "color": "#4B2E2B",
        "rate": False
    },
    "Unemployment Rate": {
        "category": "National Employment",
        "population": "National",
        "unit": "Unemployment Rate (%)",
        "color": "#222222",
        "rate": True
    },
    "Black or African American Unemployment Rate": {
        "category": "Demographic Employment",
        "population": "Black or African American",
        "unit": "Unemployment Rate (%)",
        "color": "#C87991",
        "rate": True
    },
    "Women's Labor Force Participation Rate": {
        "category": "Demographic Employment",
        "population": "Women",
        "unit": "Participation Rate (%)",
        "color": "#B83280",
        "rate": True
    },
    "Bachelor's Degree or Higher Unemployment Rate": {
        "category": "Demographic Employment",
        "population": "Bachelor's Degree or Higher",
        "unit": "Unemployment Rate (%)",
        "color": "#92654A",
        "rate": True
    },
    "Average Hourly Earnings": {
        "category": "Earnings and Working Hours",
        "population": "National",
        "unit": "Hourly Earnings ($)",
        "color": "#854C5D",
        "rate": False
    },
    "Average Weekly Hours": {
        "category": "Earnings and Working Hours",
        "population": "National",
        "unit": "Weekly Hours",
        "color": "#B88A60",
        "rate": False
    }
}

# Define statistical categories and population groups
categories = [
    "National Employment",
    "Demographic Employment",
    "Earnings and Working Hours"
]

populations = [
    "National",
    "Black or African American",
    "Women",
    "Bachelor's Degree or Higher"
]

dates = sorted(df["Date"].unique())

# Establish default filter settings
defaults = {
    "reporting_period": (dates[0], dates[-1]),
    "categories": categories,
    "populations": populations,
    "selected_indicators": list(indicators.keys()),
    "measurement": "Actual Value",
    "chart_type": "Line Chart",
    "markers": True,
    "show_dataset": True
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# Reset dashboard filters
def reset_filters():
    for key, value in defaults.items():
        st.session_state[key] = value

# Display dashboard introduction
st.title("U.S. Labor Statistics")
st.subheader("Monthly National Employment Trends")

st.write(
    "Monitor monthly changes in the U.S. labor market "
    "with data from the "
    "U.S. Bureau of Labor Statistics."
)

st.divider()

st.caption(
    f"Available Reporting Period: {df['Date'].min():%B %Y} – "
    f"{df['Date'].max():%B %Y}"
)

# Create dashboard filters
st.sidebar.header("Dashboard Filters")

start_date, end_date = st.sidebar.select_slider(
    "Select Reporting Period",
    options=dates,
    value=(dates[0], dates[-1]),
    format_func=lambda date: pd.Timestamp(date).strftime("%b %Y"),
    key="reporting_period"
)

selected_categories = st.sidebar.multiselect(
    "Statistical Category",
    options=categories,
    key="categories"
)

selected_populations = st.sidebar.multiselect(
    "Population Group",
    options=populations,
    key="populations"
)

selected_indicators = st.sidebar.multiselect(
    "Employment Indicators",
    options=list(indicators.keys()),
    key="selected_indicators"
)

st.sidebar.divider()

# Select the statistical measurement
measurement = st.sidebar.radio(
    "Measurement Type",
    [
        "Actual Value",
        "Month-over-Month Change",
        "Year-over-Year Change"
    ],
    key="measurement"
)

st.sidebar.divider()

# Configure visualization preferences
st.sidebar.subheader("Visualization Preferences")

chart_type = st.sidebar.radio(
    "Chart Type",
    ["Line Chart", "Bar Chart"],
    key="chart_type"
)

show_markers = st.sidebar.checkbox(
    "Display Data Markers",
    key="markers",
    disabled=(chart_type == "Bar Chart")
)

show_dataset = st.sidebar.checkbox(
    "Show Employment Dataset",
    key="show_dataset"
)

st.sidebar.button(
    "Reset Filters",
    on_click=reset_filters,
    width="stretch"
)

# Identify indicators that satisfy all selected filters
active_indicators = [
    indicator
    for indicator in selected_indicators
    if indicators[indicator]["category"] in selected_categories
    and indicators[indicator]["population"] in selected_populations
]

# Calculate monthly and annual changes
# Use calendar months to preserve missing observations
transformed_data = []

for indicator, observations in df.groupby("Indicator"):

    observations = observations.set_index("Date").sort_index()

    monthly_dates = pd.date_range(
        observations.index.min(),
        observations.index.max(),
        freq="MS"
    )

    observations = observations.reindex(monthly_dates)
    observations.index.name = "Date"
    observations["Indicator"] = indicator

    values = observations["Value"]

    if indicators[indicator]["rate"]:

        observations["Monthly Change"] = values.diff(1)
        observations["Annual Change"] = values.diff(12)

    else:

        observations["Monthly Change"] = (
            values.pct_change(periods=1, fill_method=None) * 100
        )

        observations["Annual Change"] = (
            values.pct_change(periods=12, fill_method=None) * 100
        )

    transformed_data.append(observations.reset_index())

analysis_df = pd.concat(
    transformed_data,
    ignore_index=True
)

# Identify the selected measurement column
measurement_columns = {
    "Actual Value": "Value",
    "Month-over-Month Change": "Monthly Change",
    "Year-over-Year Change": "Annual Change"
}

value_column = measurement_columns[measurement]

# Apply dashboard filters
filtered_df = analysis_df[
    (analysis_df["Date"] >= start_date)
    & (analysis_df["Date"] <= end_date)
    & (analysis_df["Indicator"].isin(active_indicators))
].copy()

# Display the selected reporting period
st.caption(
    f"Selected Reporting Period: "
    f"{pd.Timestamp(start_date):%B %Y} – "
    f"{pd.Timestamp(end_date):%B %Y}"
)

# Handle empty filter selections
if not active_indicators:
    st.warning(
        "No employment indicators match the selected filters. "
        "Adjust your selections or reset the filters."
    )
    st.stop()

# Determine measurement units
def get_unit(indicator):

    if measurement == "Actual Value":
        return indicators[indicator]["unit"]

    if indicators[indicator]["rate"]:
        return "Change (Percentage Points)"

    return "Percentage Change (%)"

# Format values for the labor market overview
def format_value(indicator, value):

    if measurement != "Actual Value":

        if indicators[indicator]["rate"]:
            return f"{value:+.2f} pp"

        return f"{value:+.2f}%"

    if indicators[indicator]["rate"]:
        return f"{value:.1f}%"

    if indicator == "Average Hourly Earnings":
        return f"${value:,.2f}"

    if indicator == "Average Weekly Hours":
        return f"{value:.1f} hrs"

    return f"{value:,.0f}K"

# Retrieve the latest available observation
def latest_value(indicator):

    observations = filtered_df[
        filtered_df["Indicator"] == indicator
    ].dropna(subset=[value_column]).sort_values("Date")

    if observations.empty:
        return "N/A", "No available data"

    latest = observations.iloc[-1]

    return (
        format_value(indicator, latest[value_column]),
        latest["Date"].strftime("%B %Y")
    )

# Display the labor market overview
st.subheader("Labor Market Overview")

overview_indicators = [
    "Unemployment Rate",
    "Black or African American Unemployment Rate",
    "Women's Labor Force Participation Rate",
    "Bachelor's Degree or Higher Unemployment Rate"
]

overview_labels = {
    "Unemployment Rate": "National Unemployment",
    "Black or African American Unemployment Rate":
        "Black Unemployment",
    "Women's Labor Force Participation Rate":
        "Women's Labor Force Participation",
    "Bachelor's Degree or Higher Unemployment Rate":
        "Bachelor's or Higher Unemployment"
}

visible_overview = [
    indicator
    for indicator in overview_indicators
    if indicator in active_indicators
]

# Display other selected indicators if no rates are selected
if not visible_overview:
    visible_overview = active_indicators

columns = st.columns(len(visible_overview))

for column, indicator in zip(columns, visible_overview):

    value, reporting_date = latest_value(indicator)

    with column:

        st.metric(
            overview_labels.get(indicator, indicator),
            value
        )

        st.caption(reporting_date)

st.caption(
    f"Latest available observations within the selected "
    f"reporting period | {measurement}"
)

if measurement != "Actual Value":

    st.caption(
        "Changes in rates are expressed in percentage points. "
        "Changes in employment, earnings, and working hours "
        "are expressed as percentages."
    )

st.divider()

# Create employment visualizations
def create_chart(indicator):

    chart_data = filtered_df[
        filtered_df["Indicator"] == indicator
    ].sort_values("Date")

    chart_title = indicator

    if measurement != "Actual Value":
        chart_title += f" — {measurement}"

    labels = {
        "Date": "Reporting Month",
        value_column: get_unit(indicator)
    }

    color = indicators[indicator]["color"]

    if chart_type == "Line Chart":

        fig = px.line(
            chart_data,
            x="Date",
            y=value_column,
            title=chart_title,
            markers=show_markers,
            labels=labels
        )

        fig.update_traces(
            line=dict(color=color, width=2.5),
            connectgaps=False
        )

    else:

        fig = px.bar(
            chart_data,
            x="Date",
            y=value_column,
            title=chart_title,
            labels=labels
        )

        fig.update_traces(marker_color=color)

    fig.update_layout(
        hovermode="x unified",
        height=400
    )

    if measurement != "Actual Value":

        fig.add_hline(
            y=0,
            line_dash="dot",
            line_color="#888888"
        )

    return fig

# Display charts within each statistical category
def display_category(category, heading):

    category_indicators = [
        indicator
        for indicator in active_indicators
        if indicators[indicator]["category"] == category
    ]

    if not category_indicators:
        return False

    st.subheader(heading)

    columns = st.columns(len(category_indicators))

    for column, indicator in zip(columns, category_indicators):

        with column:

            chart_data = filtered_df[
                filtered_df["Indicator"] == indicator
            ]

            if chart_data[value_column].notna().any():

                st.plotly_chart(
                    create_chart(indicator),
                    width="stretch"
                )

            else:

                st.info(
                    f"No available observations for {indicator} "
                    f"under the selected measurement and period."
                )

    return True

# Display national employment trends
if display_category(
    "National Employment",
    "National Employment Trends"
):
    st.divider()

# Display demographic employment trends
if display_category(
    "Demographic Employment",
    "Demographic Employment Trends"
):

    st.caption(
        "The educational attainment indicator represents "
        "individuals aged 25 years and older."
    )

    st.caption(
        "Note: October 2025 household survey data are "
        "unavailable due to the federal government shutdown."
    )

    st.divider()

# Compare unemployment rates across selected populations
comparison_indicators = [
    "Unemployment Rate",
    "Black or African American Unemployment Rate",
    "Bachelor's Degree or Higher Unemployment Rate"
]

comparison_indicators = [
    indicator
    for indicator in comparison_indicators
    if indicator in active_indicators
]

if len(comparison_indicators) >= 2:

    st.subheader("Comparative Unemployment Trends")

    comparison_df = filtered_df[
        filtered_df["Indicator"].isin(comparison_indicators)
    ].sort_values("Date")

    color_map = {
        indicator: indicators[indicator]["color"]
        for indicator in comparison_indicators
    }

    comparison_labels = {
        "Date": "Reporting Month",
        value_column: get_unit(comparison_indicators[0]),
        "Indicator": "Employment Indicator"
    }

    if chart_type == "Line Chart":

        fig = px.line(
            comparison_df,
            x="Date",
            y=value_column,
            color="Indicator",
            color_discrete_map=color_map,
            markers=show_markers,
            labels=comparison_labels
        )

        fig.update_traces(
            connectgaps=False,
            line=dict(width=2.5)
        )

    else:

        fig = px.bar(
            comparison_df,
            x="Date",
            y=value_column,
            color="Indicator",
            color_discrete_map=color_map,
            barmode="group",
            labels=comparison_labels
        )

    fig.update_layout(
        height=450,
        hovermode="x unified",
        legend=dict(
            orientation="h",
            y=-0.25,
            x=0
        )
    )

    if measurement != "Actual Value":

        fig.add_hline(
            y=0,
            line_dash="dot",
            line_color="#888888"
        )

    if comparison_df[value_column].notna().any():

        st.plotly_chart(fig, width="stretch")

    else:

        st.info(
            "No comparative observations are available "
            "for the selected reporting period."
        )

    st.divider()

# Display earnings and working hours
if display_category(
    "Earnings and Working Hours",
    "Earnings and Working Hours"
):

    st.caption(
        "Indicators represent employees on private nonfarm "
        "payrolls."
    )

    st.divider()

# Display the collected employment dataset
if show_dataset:

    st.subheader("Employment Dataset")

    display_df = filtered_df[
        ["Date", "Indicator", value_column]
    ].copy()

    display_df = display_df.rename(
        columns={value_column: measurement}
    )

    display_df["Unit"] = display_df["Indicator"].map(get_unit)

    display_df["Date"] = (
        display_df["Date"].dt.strftime("%B %Y")
    )

    display_df[measurement] = (
        display_df[measurement].round(2)
    )

    st.dataframe(
        display_df,
        width="stretch",
        hide_index=True
    )

    st.divider()

# Display the data source
st.caption("Source: U.S. Bureau of Labor Statistics")