# SurveyCTO Usage Report Generator

![image](usage_report.png)

A Python utility for processing and analyzing SurveyCTO server [usage reports](https://docs.surveycto.com/04-monitoring-and-management/01-the-basics/02.managing-data.html) across multiple reporting periods.

## Overview

This script processes SurveyCTO server usage reports, merges data across time periods, and generates statistical summaries. It handles both aggregated (team-level) and detailed (form-level) reports, automatically extracting data from usage reports available from the SurveyCTO server in batches.

## Features

- Automatically extracts zip files containing usage reports (less than 100KB in size)
- Generates four types of summary reports:
  1. Aggregated report summary - Shows total mobile and web submissions across all periods
  2. Detailed report summary - Provides form-level statistics from all detailed reports
  3. Aggregated report by period - Shows period-by-period breakdown of submission data
  4. Team-specific reports - Creates separate reports for each team when multiple teams exist
- Choose between a consolidated Excel report or separate CSV files

## Requirements

- Python 3.6+
- Required packages:
  - pandas
  - openpyxl (for Excel output)

## Installation

### Setting Up a Virtual Environment

It's recommended to run this script in a virtual environment to manage dependencies properly.

#### Creating a Virtual Environment

1. Navigate to your project directory:
   ```bash
   cd /path/to/project
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv-scto-usage-reports
   ```

#### Activating the Virtual Environment

**On Windows:**
```bash
scto-venv\Scripts\activate
```

**On macOS and Linux:**
```bash
source scto-venv/bin/activate
```

#### Installing Dependencies

With the virtual environment activated, install the required packages:
```bash
pip install pandas openpyxl
```

## Usage

Basic usage (processes files in current directory and outputs as Excel):
```bash
python scto-usage-reports.py
```

Process files in a specific directory:
```bash
python scto-usage-reports.py /path/to/reports
```

Output as CSV files instead of Excel:
```bash
python scto-usage-reports.py --exportformat csv
```

## Input File Requirements

The script processes CSV files with the following naming pattern:
```
servername_aggregated_report_Month_Day_Year_to_Month_Day_Year.csv
servername_detailed_report_Month_Day_Year_to_Month_Day_Year.csv
```

**Example:** `roomtoread_aggregated_report_April_4_2025_to_May_1_2025.csv`

It also automatically extracts zip files with "usage_reports" in the filename.

## Output

### Excel Output (Default)
A single workbook named `scto_usage_reports.xlsx` containing these sheets:

1. **aggregated_report_summary** - Shows:
   - Date range of all processed reports
   - Total mobile submissions across all periods
   - Total web submissions across all periods
   - Total of all submissions (mobile + web)

2. **detailed_report_summary** - Shows:
   - Date range of all processed reports
   - Form-level data from the most recent report
   - Sum of mobile and web submissions for each form across all periods

3. **aggregated_report_by_period** - Shows:
   - Date range of all processed reports
   - Period-by-period breakdown of submission data
   - Columns for period start/end dates, allocated space, and submission counts

4. **Team-specific sheets** - Shows:
   - One sheet per team (when multiple teams exist)
   - Period-by-period submission data for each team
   - Team sheets are named following the pattern "team_teamname"

### CSV Output
Multiple CSV files with the same content as the Excel sheets:
- `aggregated_report_summary.csv`
- `detailed_report_summary.csv`
- `aggregated_report_by_period.csv`
- One CSV file per team (if multiple teams exist)

## Excel Formatting Features

- Bold formatting for report titles and headers
- Proper date formatting (MM/DD/YYYY)
- Auto-adjusted column widths (excluding title row)
- Consistent formatting across all sheets

## Troubleshooting

If you encounter any issues:

1. **Missing files**: Ensure your CSV files follow the expected naming convention
2. **Header errors**: Check that CSV files contain all the required headers
3. **Date parsing errors**: Verify that dates in filenames follow the Month_Day_Year format

If the script identifies issues with any files, it will display reasons why they were skipped.

## Notes

- Files in zip archives are automatically extracted before processing
- The script will overwrite existing output files without warning
- When multiple teams exist, values are summed per period in the aggregated report
