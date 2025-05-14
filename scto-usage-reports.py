#!/usr/bin/env python3
"""
SurveyCTO Usage Report Generator
This script processes SurveyCTO server usage reports and generates statistics.
"""

import os
import re
import sys
import csv
import zipfile
import argparse
import pandas as pd
import datetime as dt
from pathlib import Path

# Define expected headers for each report type
AGGREGATED_HEADERS = [
    'Top-level group', 'Team', 'Team Reference Code', 
    'Allocated space (MB)', 'Mobile submissions', 'Web submissions'
]

DETAILED_HEADERS = [
    'Object type', 'Object ID', 'Top-level group', 'Team', 'Team Reference Code',
    'Allocated space (MB)', 'Mobile submissions', 'Web submissions'
]

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Process SurveyCTO usage reports')
    parser.add_argument('directory', nargs='?', default=os.getcwd(),
                        help='Directory containing the report files (default: current directory)')
    parser.add_argument('--exportformat', choices=['csv', 'xlsx'], default='xlsx',
                        help='Export format (default: xlsx)')
    return parser.parse_args()

def extract_report_archives(directory):
    """Extract zip files containing usage reports."""
    for file in os.listdir(directory):
        filepath = os.path.join(directory, file)
        
        # Check if it's a zip file matching our pattern
        if file.endswith('.zip') and "usage_reports" in file and os.path.isfile(filepath):
            # Check file size (less than 100KB = 100*1024 bytes)
            if os.path.getsize(filepath) < 100 * 1024:
                try:
                    with zipfile.ZipFile(filepath, 'r') as zip_ref:
                        print(f"Extracting: {file}")
                        zip_ref.extractall(directory)
                except Exception as e:
                    print(f"Error extracting {file}: {str(e)}")
            else:
                print(f"Skipping {file}: file size exceeds 100KB")
        elif file.endswith('.zip'):
            print(f"Skipping {file}: does not contain 'usage_reports' in filename")

def parse_date_from_filename(filename):
    """Extract start and end dates from the filename."""
    # Extract dates from filename pattern: servername_report_type_Date1_to_Date2.csv
    match = re.search(r'_([A-Za-z]+_\d+_\d+)_to_([A-Za-z]+_\d+_\d+)\.csv$', filename)
    
    if not match:
        return None, None
    
    start_date_str, end_date_str = match.groups()
    
    try:
        # Parse dates like "April_4_2025"
        start_date = dt.datetime.strptime(start_date_str, "%B_%d_%Y")
        end_date = dt.datetime.strptime(end_date_str, "%B_%d_%Y")
        return start_date, end_date
    except ValueError:
        return None, None

def validate_file(filepath, report_type):
    """Validate that the CSV file has the expected headers."""
    try:
        df = pd.read_csv(filepath)
        expected_headers = AGGREGATED_HEADERS if report_type == 'aggregated' else DETAILED_HEADERS
        
        # Check if all expected headers are present
        missing_headers = [h for h in expected_headers if h not in df.columns]
        if missing_headers:
            return False, f"Missing headers: {', '.join(missing_headers)}"
        
        # Ensure numeric columns are numeric
        numeric_cols = ['Allocated space (MB)', 'Mobile submissions', 'Web submissions']
        for col in numeric_cols:
            if col in df.columns:
                try:
                    df[col] = pd.to_numeric(df[col])
                except:
                    return False, f"Column '{col}' contains non-numeric values"
        
        return True, df
    except Exception as e:
        return False, f"Error reading file: {str(e)}"

def find_report_files(directory):
    """Find and categorize report files in the directory."""
    aggregated_reports = []
    detailed_reports = []
    skipped_files = []
    
    # Find CSV files in the directory
    for file in os.listdir(directory):
        if not file.endswith('.csv'):
            continue
            
        filepath = os.path.join(directory, file)
        
        # Check if it's an aggregated or detailed report
        if '_aggregated_report_' in file:
            start_date, end_date = parse_date_from_filename(file)
            if start_date and end_date:
                is_valid, result = validate_file(filepath, 'aggregated')
                if is_valid:
                    aggregated_reports.append({
                        'filepath': filepath,
                        'filename': file,
                        'start_date': start_date,
                        'end_date': end_date,
                        'data': result
                    })
                else:
                    skipped_files.append((file, result))
            else:
                skipped_files.append((file, "Could not parse dates from filename"))
                
        elif '_detailed_report_' in file:
            start_date, end_date = parse_date_from_filename(file)
            if start_date and end_date:
                is_valid, result = validate_file(filepath, 'detailed')
                if is_valid:
                    detailed_reports.append({
                        'filepath': filepath,
                        'filename': file,
                        'start_date': start_date,
                        'end_date': end_date,
                        'data': result
                    })
                else:
                    skipped_files.append((file, result))
            else:
                skipped_files.append((file, "Could not parse dates from filename"))
        else:
            skipped_files.append((file, "Does not match expected naming convention"))
    
    # Sort reports by start_date
    aggregated_reports.sort(key=lambda x: x['start_date'])
    detailed_reports.sort(key=lambda x: x['start_date'])
    
    return aggregated_reports, detailed_reports, skipped_files

def create_aggregated_summary(aggregated_reports):
    """Create the aggregated summary report (Output 1)."""
    if not aggregated_reports:
        return None
    
    # Calculate total submissions across all reports
    total_mobile = sum(report['data']['Mobile submissions'].sum() for report in aggregated_reports)
    total_web = sum(report['data']['Web submissions'].sum() for report in aggregated_reports)
    total_all = total_mobile + total_web
    
    # Create a simple dataframe with the required format
    data = [
        ["Mobile Submissions", total_mobile],
        ["Web Submissions", total_web],
        ["All Submissions", total_all]
    ]
    df = pd.DataFrame(data, columns=["Metric", "Value"])
    
    # Add metadata at the top
    first_date = min(report['start_date'] for report in aggregated_reports)
    last_date = max(report['end_date'] for report in aggregated_reports)
    date_range = f"{first_date.strftime('%m/%d/%Y')} - {last_date.strftime('%m/%d/%Y')}"
        
    metadata = [
        ["Aggregated Report Summary", ""],
        ["Date range:", date_range],
        ["", ""]
    ]
    metadata_df = pd.DataFrame(metadata)
    
    return {'metadata': metadata_df, 'data': df}

def create_detailed_summary(detailed_reports):
    """Create the detailed summary report (Output 2)."""
    if not detailed_reports:
        return None
    
    # Get overall date range
    first_date = min(report['start_date'] for report in detailed_reports)
    last_date = max(report['end_date'] for report in detailed_reports)
    date_range = f"{first_date.strftime('%m/%d/%Y')} - {last_date.strftime('%m/%d/%Y')}"
    
    # Use the most recent report for reference data
    latest_report = max(detailed_reports, key=lambda x: x['end_date'])
    
    # Get all unique form IDs across all reports
    all_forms = set()
    for report in detailed_reports:
        all_forms.update(report['data']['Object ID'].unique())
    
    # Create rows for each form
    rows = []
    for form_id in sorted(all_forms):
        # Get data from the most recent report
        latest_form_data = latest_report['data'][latest_report['data']['Object ID'] == form_id]
        
        if not latest_form_data.empty:
            # Form exists in the latest report
            row = {
                'Form ID': form_id,
                'Top-level group': latest_form_data['Top-level group'].iloc[0],
                'Team': latest_form_data['Team'].iloc[0],
                'Team Reference Code': latest_form_data['Team Reference Code'].iloc[0],
                'Allocated space (MB)': latest_form_data['Allocated space (MB)'].iloc[0],
                'Mobile submissions': 0,
                'Web submissions': 0
            }
        else:
            # Form doesn't exist in the latest report, use placeholder data
            row = {
                'Form ID': form_id,
                'Top-level group': 'N/A',
                'Team': 'N/A',
                'Team Reference Code': '',
                'Allocated space (MB)': 0,
                'Mobile submissions': 0,
                'Web submissions': 0
            }
        
        # Sum submissions across all reports
        for report in detailed_reports:
            form_data = report['data'][report['data']['Object ID'] == form_id]
            if not form_data.empty:
                row['Mobile submissions'] += form_data['Mobile submissions'].iloc[0]
                row['Web submissions'] += form_data['Web submissions'].iloc[0]
        
        # Calculate total submissions
        row['All Submissions'] = row['Mobile submissions'] + row['Web submissions']
        rows.append(row)
    
    # Create metadata
    metadata = [
        ["Detailed Report Summary", ""],
        ["Date range:", date_range],
        ["", ""]
    ]
    metadata_df = pd.DataFrame(metadata)
    
    return {'metadata': metadata_df, 'data': pd.DataFrame(rows)}


def create_aggregated_by_period(aggregated_reports):
    """Create the aggregated report by period (Output 3)."""
    if not aggregated_reports:
        return None
    
    # Get overall date range correctly
    first_date = min(report['start_date'] for report in aggregated_reports)
    last_date = max(report['end_date'] for report in aggregated_reports)
    date_range = f"{first_date.strftime('%m/%d/%Y')} - {last_date.strftime('%m/%d/%Y')}"
    
    # Create a DataFrame with period dates and aggregated values
    period_data = []
    
    for report in aggregated_reports:
        # Sum values for all teams in this period
        allocated_space = report['data']['Allocated space (MB)'].sum()
        mobile_submissions = report['data']['Mobile submissions'].sum()
        web_submissions = report['data']['Web submissions'].sum()
        
        period_data.append({
            'Period Start Date': report['start_date'].strftime('%m/%d/%Y'),
            'Period End Date': report['end_date'].strftime('%m/%d/%Y'),
            'Allocated space (MB)': allocated_space,
            'Mobile submissions': mobile_submissions,
            'Web submissions': web_submissions,
            'All submissions': mobile_submissions + web_submissions
        })
    
    df = pd.DataFrame(period_data)
    
    # Add metadata at the top
    metadata_df = pd.DataFrame({
        'Metadata': ["Aggregated Report by Period", f"Date range: {date_range}", ""]
    })
    
    return {'metadata': metadata_df, 'data': df}

def create_team_reports(aggregated_reports):
    """Create team-specific reports (Output 4)."""
    if not aggregated_reports:
        return None
    
    # Get overall date range correctly
    first_date = min(report['start_date'] for report in aggregated_reports)
    last_date = max(report['end_date'] for report in aggregated_reports)
    date_range = f"{first_date.strftime('%m/%d/%Y')} - {last_date.strftime('%m/%d/%Y')}"
    
    # Extract all unique teams across all reports
    all_teams = set()
    for report in aggregated_reports:
        # Convert team values to strings to avoid type issues
        teams = [str(team) for team in report['data']['Team'].unique() if not pd.isna(team)]
        all_teams.update(teams)
    
    # Skip if there's only one team
    if len(all_teams) <= 1:
        return None
    
    # Create a report for each team
    team_reports = {}
    
    for team in sorted(all_teams):  # Sort teams alphabetically
        team_data = []
        
        for report in aggregated_reports:
            # Convert team column to string for comparison
            report['data']['Team_str'] = report['data']['Team'].astype(str)
            
            # Find rows for this team
            team_rows = report['data'][report['data']['Team_str'] == team]
            
            # If team exists in this report, sum its values
            if not team_rows.empty:
                allocated_space = team_rows['Allocated space (MB)'].sum()
                mobile_submissions = team_rows['Mobile submissions'].sum()
                web_submissions = team_rows['Web submissions'].sum()
            else:
                # Team doesn't appear in this period
                allocated_space = 0
                mobile_submissions = 0
                web_submissions = 0
            
            team_data.append({
                'Period Start Date': report['start_date'].strftime('%m/%d/%Y'),
                'Period End Date': report['end_date'].strftime('%m/%d/%Y'),
                'Allocated space (MB)': allocated_space,
                'Mobile submissions': mobile_submissions,
                'Web submissions': web_submissions,
                'All submissions': mobile_submissions + web_submissions
            })
        
        # Format the team name correctly: "team_" + lowercase with spaces as underscores
        safe_team_name = f"team_{team.lower().replace(' ', '_')}"
        
        metadata_df = pd.DataFrame({
            'Metadata': [f"Team Report: {team}", f"Date range: {date_range}", ""]
        })
        
        team_reports[safe_team_name] = {
            'metadata': metadata_df,
            'data': pd.DataFrame(team_data)
        }
    
    return team_reports


def export_to_csv(reports, directory):
    """Export all reports to CSV files."""
    # Export aggregated summary
    if reports['aggregated_summary']:
        # Combine metadata and data
        with open(os.path.join(directory, 'aggregated_report_summary.csv'), 'w', newline='') as f:
            reports['aggregated_summary']['metadata'].to_csv(f, index=False, header=False)
            reports['aggregated_summary']['data'].to_csv(f, index=False, mode='a')
    
    # Export detailed summary
    if reports['detailed_summary']:
        # Combine metadata and data
        with open(os.path.join(directory, 'detailed_report_summary.csv'), 'w', newline='') as f:
            reports['detailed_summary']['metadata'].to_csv(f, index=False, header=False)
            reports['detailed_summary']['data'].to_csv(f, index=False, mode='a')
    
    # Export aggregated by period
    if reports['aggregated_by_period'] is not None:
        with open(os.path.join(directory, 'aggregated_report_by_period.csv'), 'w', newline='') as f:
            reports['aggregated_by_period']['metadata'].to_csv(f, index=False, header=False)
            reports['aggregated_by_period']['data'].to_csv(f, index=False, mode='a')
    
    # Export team reports
    if reports['team_reports']:
        for team_name, report in reports['team_reports'].items():
            # Replace any characters that would be invalid in filenames
            safe_team_name = re.sub(r'[^\w\-_]', '_', team_name)
            with open(os.path.join(directory, f"{safe_team_name}.csv"), 'w', newline='') as f:
                report['metadata'].to_csv(f, index=False, header=False)
                report['data'].to_csv(f, index=False, mode='a')

def export_to_xlsx(reports, directory):
    """Export all reports to a single Excel workbook."""
    from openpyxl.utils import get_column_letter
    from openpyxl.styles import Font, Alignment, PatternFill

    # Create Excel writer
    excel_path = os.path.join(directory, 'scto_usage_reports.xlsx')
    
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        # 1. Export aggregated summary
        if reports['aggregated_summary']:
            # Create sheet
            pd.DataFrame([["Aggregated Report Summary"]]).to_excel(
                writer, sheet_name='aggregated_report_summary', 
                index=False, header=False
            )
            # Add date range
            pd.DataFrame([["Date range:", reports['aggregated_summary']['metadata'].iloc[1, 1]]]).to_excel(
                writer, sheet_name='aggregated_report_summary',
                startrow=1, index=False, header=False
            )
            # Add data
            reports['aggregated_summary']['data'].to_excel(
                writer, sheet_name='aggregated_report_summary',
                startrow=3, index=False
            )
        
        # 2. Export detailed summary
        if reports['detailed_summary']:
            # Create sheet
            pd.DataFrame([["Detailed Report Summary"]]).to_excel(
                writer, sheet_name='detailed_report_summary', 
                index=False, header=False
            )
            # Add date range
            pd.DataFrame([["Date range:", reports['detailed_summary']['metadata'].iloc[1, 1]]]).to_excel(
                writer, sheet_name='detailed_report_summary',
                startrow=1, index=False, header=False
            )
            # Add data
            reports['detailed_summary']['data'].to_excel(
                writer, sheet_name='detailed_report_summary',
                startrow=3, index=False
            )
        
        # 3. Export aggregated by period
        if reports['aggregated_by_period'] is not None:
            # Create sheet
            pd.DataFrame([["Aggregated Report by Period"]]).to_excel(
                writer, sheet_name='aggregated_report_by_period', 
                index=False, header=False
            )
            # Add date range
            date_text = reports['aggregated_by_period']['metadata'].iloc[1, 0]
            if "Date range:" in date_text:
                date_range = date_text.replace("Date range:", "").strip()
            else:
                date_range = date_text
            pd.DataFrame([["Date range:", date_range]]).to_excel(
                writer, sheet_name='aggregated_report_by_period',
                startrow=1, index=False, header=False
            )
            # Add data
            reports['aggregated_by_period']['data'].to_excel(
                writer, sheet_name='aggregated_report_by_period',
                startrow=3, index=False
            )
        
        # 4. Export team reports
        if reports['team_reports']:
            for team_name, report in reports['team_reports'].items():
                # Team names need to be valid Excel sheet names
                safe_sheet_name = str(team_name)[:31]
                
                # Format team name for display (remove 'team_' prefix, capitalize)
                display_name = team_name
                if team_name.startswith('team_'):
                    display_name = team_name[5:].replace('_', ' ').title()
                
                # Create sheet
                pd.DataFrame([[f"Team Report: {display_name}"]]).to_excel(
                    writer, sheet_name=safe_sheet_name, 
                    index=False, header=False
                )
                # Add date range
                date_text = report['metadata'].iloc[1, 0]
                if "Date range:" in date_text:
                    date_range = date_text.replace("Date range:", "").strip()
                else:
                    date_range = date_text
                pd.DataFrame([["Date range:", date_range]]).to_excel(
                    writer, sheet_name=safe_sheet_name,
                    startrow=1, index=False, header=False
                )
                # Add data
                report['data'].to_excel(
                    writer, sheet_name=safe_sheet_name,
                    startrow=3, index=False
                )
        
        # Apply formatting
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]
            # Bold the title
            worksheet['A1'].font = Font(bold=True)
            # Auto-adjust column widths, ignoring row 1
            for column in worksheet.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    # Skip cells in row 1
                    if cell.row == 1:
                        continue
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = (max_length + 2)
                worksheet.column_dimensions[column_letter].width = adjusted_width


def main():
    """Main function to run the script."""
    args = parse_arguments()
    
    # Extract any zip files with usage reports
    extract_report_archives(args.directory)
    
    # Find and categorize report files
    aggregated_reports, detailed_reports, skipped_files = find_report_files(args.directory)
    
    # Print skipped files and reasons
    if skipped_files:
        print("\nSkipped files:")
        for file, reason in skipped_files:
            print(f"  {file}: {reason}")
    
    # Check if any valid reports were found
    if not aggregated_reports and not detailed_reports:
        print("\nNo valid report files found. Exiting.")
        sys.exit(1)
    
    # Generate reports
    reports = {
        'aggregated_summary': create_aggregated_summary(aggregated_reports),
        'detailed_summary': create_detailed_summary(detailed_reports),
        'aggregated_by_period': create_aggregated_by_period(aggregated_reports),
        'team_reports': create_team_reports(aggregated_reports)
    }
    
    # Export reports in the specified format
    if args.exportformat == 'csv':
        export_to_csv(reports, args.directory)
        print(f"\nExported CSV files to {args.directory}")
    else:
        export_to_xlsx(reports, args.directory)
        print(f"\nExported Excel file to {args.directory}/scto_usage_reports.xlsx")

if __name__ == "__main__":
    main()
