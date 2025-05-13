# SurveyCTO Usage Report Generator

A Python utility for processing and analyzing SurveyCTO server usage reports.

## Overview

This script processes SurveyCTO server usage reports, merges data across reporting periods, and generates statistical summaries. It handles both aggregated (team-level) and detailed (form-level) reports, automatically extracting data from properly formatted CSV files or zip archives.

## Features

- Automatically extracts small zip files containing usage reports
- Validates CSV file headers and content
- Generates four different types of summary reports:
  1. Aggregated report summary (mobile and web submissions totals)
  2. Detailed report summary (form-level statistics)
  3. Period-by-period aggregated summary
  4. Team-specific reports (when multiple teams exist)
- Outputs in either CSV format (multiple files) or a single Excel workbook

## Requirements

- Python 3.6+
- Required packages:
  - `pandas`
  - `openpyxl` (for Excel output)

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
   python -m venv scto-venv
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

Once activated, your command prompt should show the environment name, like:
```
(scto-venv) $
```

#### Installing Dependencies

With the virtual environment activated, install the required packages:
```bash
pip install pandas openpyxl
```

#### Deactivating the Virtual Environment

When you're done working with the script, you can deactivate the virtual environment by simply running:
```bash
deactivate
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

It also automatically extracts zip files (under 100KB) with `usage_reports` in the filename.

## Output

### Excel Output (Default)
A single workbook named `scto_usage_reports.xlsx` containing these sheets:
- `aggregated_report_summary` - Summary statistics for aggregated reports
- `detailed_report_summary` - Summary statistics for detailed reports
- `aggregated_report_by_period` - Period-by-period breakdown of aggregate statistics
- One sheet per team (if multiple teams exist) with period-by-period statistics

### CSV Output
Multiple CSV files:
- `aggregated_report_summary.csv`
- `detailed_report_summary.csv`
- `aggregated_report_by_period.csv`
- One file per team (if multiple teams exist)

## Error Handling

The script validates input files and provides specific error messages when files don't meet requirements. Skipped files are reported with the reason they were skipped.

## Troubleshooting

### Missing Dependencies
If you encounter errors about missing modules, ensure you've activated your virtual environment and installed all dependencies.

### File Format Issues
Make sure your CSV files follow the expected format and naming convention. The script will report specific validation errors.

## Notes

- If a report period contains multiple teams, their statistics are summed in the period summary.
- Team-specific reports are only generated when multiple teams are detected.
- All dates in output reports are formatted as MM/DD/YYYY.
