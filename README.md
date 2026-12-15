# U.S. Labor Statistics

[View Live Dashboard](https://bls-dashboard1.streamlit.app/)

## Project Overview

This dashboard displays monthly national employment
trends using data published by the U.S. Bureau of Labor Statistics.
The dashboard provides insights into employment,
unemployment, workforce participation, earnings, and working
hours through customizable visualizations.


## Employment Indicators

The dashboard incorporates seven seasonally adjusted indicators:

- Nonfarm Payroll Employment
- National Unemployment Rate
- Black or African American Unemployment Rate
- Women's Labor Force Participation Rate
- Bachelor's Degree or Higher Unemployment Rate
- Average Hourly Earnings
- Average Weekly Hours

## Dashboard Features

- Adjustable reporting period
- Statistical category and population group filters
- Individual employment indicator selection
- Month-over-month and year-over-year change calculations
- Interactive line and bar charts
- Comparative unemployment visualizations
- Customizable data markers
- Interactive employment dataset
- Automated data retrieval and historical data preservation

## Data Source

Data are collected through the BLS Public Data API.

- [BLS Public Data API](https://www.bls.gov/developers/)
- [Employment Situation Report](https://www.bls.gov/news.release/empsit.htm)

The dataset contains monthly observations beginning in January
2025. Missing observations are preserved to maintain data
integrity.

## Technologies Used

- Python
- Pandas
- Requests
- Streamlit
- Plotly
- GitHub Actions

## Project Structure

```text
bls-dashboard/
├── .github/
│   └── workflows/
│       └── automation.yml
├── .streamlit/
│   └── config.toml
├── data/
│   └── employment_data.csv
├── .gitignore
├── bls_data.py
├── dashboard.py
├── requirements.txt
└── README.md
```

## Installation and Replication

### 1. Clone the repository

Download or clone this repository from GitHub.

### 2. Navigate to the project directory

```bash
cd bls-dashboard
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### 5. Install the required dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Retrieve the latest employment statistics

```bash
python bls_data.py
```

### 7. Launch the dashboard

```bash
python -m streamlit run dashboard.py
```

The dashboard can be accessed locally at:

http://localhost:8501

## Data Automation

GitHub Actions is configured to check for new BLS employment
statistics daily. The data collection script preserves historical
observations, incorporates newly released statistics and revisions
within the requested reporting years, and prevents duplicate
records.

Changes to the dataset are committed to the repository when
new or revised observations are detected.

## Data Considerations

- Changes in unemployment and labor force participation rates
  are expressed in percentage points.
- Changes in employment, earnings, and working hours are
  expressed as percentages.
- Hourly earnings are not adjusted for inflation.
- October 2025 household survey observations are unavailable
  due to the federal government shutdown.
- Annual change calculations require twelve months of preceding
  data.

