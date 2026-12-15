import requests
import pandas as pd
from datetime import datetime

# BLS Public API endpoint
url = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# Define selected BLS employment indicators
series = {
    "CES0000000001": "Nonfarm Payroll Employment",
    "LNS14000000": "Unemployment Rate",
    "CES0500000003": "Average Hourly Earnings",
    "CES0500000002": "Average Weekly Hours",
    "LNS14000006": "Black or African American Unemployment Rate",
    "LNS11300002": "Women's Labor Force Participation Rate",
    "LNS14027662": "Bachelor's Degree or Higher Unemployment Rate"
}

# Determine the current reporting year
current_year = datetime.now().year

# Specify the series and years to retrieve
payload = {
    "seriesid": list(series.keys()),
    "startyear": str(max(2025, current_year - 1)),
    "endyear": str(current_year)
}

# Request data from the BLS API
response = requests.post(url, json=payload, timeout=30)
response.raise_for_status()

# Convert the response into Python data
data = response.json()

# Display the request status
print(data["status"])
print(data.get("message", []))
# Check that the API request was successful
if data["status"] != "REQUEST_SUCCEEDED":
    raise RuntimeError(data.get("message", []))

# Create an empty list to store observations
records = []

# Extract observations from each BLS series
for item in data["Results"]["series"]:
    series_id = item["seriesID"]
    series_name = series[series_id]

    for observation in item["data"]:

        # Include monthly observations only
        if observation["period"] in [
            f"M{month:02d}" for month in range(1, 13)
        ]:
            records.append({
                "Series_ID": series_id,
                "Indicator": series_name,
                "Year": int(observation["year"]),
                "Month": int(observation["period"][1:]),
                "Value": pd.to_numeric(observation["value"], errors="coerce")
            })

# Convert observations into a Pandas DataFrame
df = pd.DataFrame(records)

# Create a date column
df["Date"] = pd.to_datetime(
    df[["Year", "Month"]].assign(Day=1)
)

# Sort observations chronologically
df = df.sort_values(
    ["Date", "Indicator"]
).reset_index(drop=True)

# Display a preview of the dataset
print(df.head(10))

# Display the number of observations
print("Total observations:", len(df))

# Verify the number of observations per indicator
print(df.groupby("Indicator").size())
from pathlib import Path

# Establish a portable file path
project_folder = Path(__file__).resolve().parent
data_folder = project_folder / "data"

# Ensure the data folder exists
data_folder.mkdir(exist_ok=True)

# Export the dataset to CSV
file_path = data_folder / "employment_data.csv"
# Preserve historical data and incorporate new observations
if file_path.exists():

    existing_df = pd.read_csv(file_path)
    existing_df["Date"] = pd.to_datetime(existing_df["Date"])

    # Combine historical and newly retrieved observations
    df = pd.concat([existing_df, df], ignore_index=True)

    # Retain the most recently retrieved observation
    df = df.drop_duplicates(
        subset=["Series_ID", "Date"],
        keep="last"
    )

# Organize the updated dataset chronologically
df = df.sort_values(
    ["Date", "Indicator"]
).reset_index(drop=True)

# Save the updated dataset
df.to_csv(file_path, index=False)

print("Dataset successfully saved to:", file_path)
# Verify dataset completeness
print("\nDATA VALIDATION")

# Check the number of unique indicators
print("\nNumber of indicators:", df["Indicator"].nunique())

# Check the historical date range
print("\nEarliest date:", df["Date"].min())
print("Latest date:", df["Date"].max())

# Check for duplicate observations
print("\nDuplicate observations:",
      df.duplicated(subset=["Series_ID", "Date"]).sum())

# Check for missing values
print("\nMissing values by column:")
print(df.isna().sum())

# Summarize observations for each indicator
print("\nObservations per indicator:")
print(df.groupby("Indicator")["Value"].agg(
    ["size", "count", "min", "max"]
))