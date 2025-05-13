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
    # Pattern for zip files: servername_usage_reports_Date1_to_Date2.zip
    zip_pattern = re.compile(r'.*_usage_reports_.*_to_.*\.zip$')
    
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
    
    return aggregated_reports, detailed_reports, skipped_files

def create_aggregated_summary(aggregated_reports):
    """Create the aggregated summary report (Output 1)."""
    if not aggregated_reports:
        return None
    
    # Create a DataFrame to store the summary data
    summary_data = {
        'Period': [],
        'Mobile submissions': [],
        'Web submissions': [],
        'All submissions': []
    }
    
    total_mobile = 0
    total_web = 0
    
    # Add periods list at the top
    periods = []
    for report in aggregated_reports:
        period = f"{report['start_date'].strftime('%m/%d/%Y')} - {report['end_date'].strftime('%m/%d/%Y')}"
        periods.append(period)
        
        # Sum up submissions for this report
        mobile_sum = report['data']['Mobile submissions'].sum()
        web_sum = report['data']['Web submissions'].sum()
        all_sum = mobile_sum + web_sum
        
        summary_data['Period'].append(period)
        summary_data['Mobile submissions'].append(mobile_sum)
        summary_data['Web submissions'].append(web_sum)
        summary_data['All submissions'].append(all_sum)
        
        total_mobile += mobile_sum
        total_web += web_sum
    
    # Add total row
    summary_data['Period'].append('Total')
    summary_data['Mobile submissions'].append(total_mobile)
    summary_data['Web submissions'].append(total_web)
    summary_data['All submissions'].append(total_mobile + total_web)
    
    df = pd.DataFrame(summary_data)
    
    # Add metadata at the top
    date_ranges = f"Date Ranges: {', '.join(periods)}"
    metadata_df = pd.DataFrame({
        'Metadata': [date_ranges, '']
    })
    
    # We'll return both dataframes and combine them during export
    return {'metadata': metadata_df, 'data': df}

def create_detailed_summary(detailed_reports):
    """Create the detailed summary report (Output 2)."""
    if not detailed_reports:
        return None
    
    # Create a DataFrame to store the summary data
    summary_data = {
        'Period': [],
        'Mobile submissions': [],
        'Web submissions': [],
        'All submissions': []
    }
    
    total_mobile = 0
    total_web = 0
    
    # Add periods list at the top
    periods = []
    for report in detailed_reports:
        period = f"{report['start_date'].strftime('%m/%d/%Y')} - {report['end_date'].strftime('%m/%d/%Y')}"
        periods.append(period)
        
        # Sum up submissions for this report
        mobile_sum = report['data']['Mobile submissions'].sum()
        web_sum = report['data']['Web submissions'].sum()
        all_sum = mobile_sum + web_sum
        
        summary_data['Period'].append(period)
        summary_data['Mobile submissions'].append(mobile_sum)
        summary_data['Web submissions'].append(web_sum)
        summary_data['All submissions'].append(all_sum)
        
        total_mobile += mobile_sum
        total_web += web_sum
    
    # Add total row
    summary_data['Period'].append('Total')
    summary_data['Mobile submissions'].append(total_mobile)
    summary_data['Web submissions'].append(total_web)
    summary_data['All submissions'].append(total_mobile + total_web)
    
    df = pd.DataFrame(summary_data)
    
    # Add metadata at the top
    date_ranges = f"Date Ranges: {', '.join(periods)}"
    metadata_df = pd.DataFrame({
        'Metadata': [date_ranges, '']
    })
    
    # We'll return both dataframes and combine them during export
    return {'metadata': metadata_df, 'data': df}

def create_aggregated_by_period(aggregated_reports):
    """Create the aggregated report by period (Output 3)."""
    if not aggregated_reports:
        return None
    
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
            'Web submissions': web_submissions
        })
    
    return pd.DataFrame(period_data)

def create_team_reports(aggregated_reports):
    """Create team-specific reports (Output 4)."""
    if not aggregated_reports:
        return None
    
    # Extract all unique teams across all reports
    all_teams = set()
    for report in aggregated_reports:
        teams = report['data']['Team'].unique()
        all_teams.update(teams)
    
    # Skip if there's only one team
    if len(all_teams) <= 1:
        return None
    
    # Create a report for each team
    team_reports = {}
    
    for team in all_teams:
        team_data = []
        
        for report in aggregated_reports:
            # Find rows for this team
            team_rows = report['data'][report['data']['Team'] == team]
            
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
                'Web submissions': web_submissions
            })
        
        team_reports[team] = pd.DataFrame(team_data)
    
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
        reports['aggregated_by_period'].to_csv(
            os.path.join(directory, 'aggregated_report_by_period.csv'), 
            index=False
        )
    
    # Export team reports
    if reports['team_reports']:
        for team, report in reports['team_reports'].items():
            # Replace any characters that would be invalid in filenames
            safe_team_name = re.sub(r'[^\w\-_]', '_', team)
            report.to_csv(
                os.path.join(directory, f"{safe_team_name}.csv"),
                index=False
            )

def export_to_xlsx(reports, directory):
    """Export all reports to a single Excel workbook."""
    # Create Excel writer
    excel_path = os.path.join(directory, 'scto_usage_reports.xlsx')
    with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
        # Export aggregated summary
        if reports['aggregated_summary']:
            # First write metadata
            reports['aggregated_summary']['metadata'].to_excel(
                writer, sheet_name='aggregated_report_summary', 
                index=False, header=False
            )
            
            # Then write data below it
            reports['aggregated_summary']['data'].to_excel(
                writer, sheet_name='aggregated_report_summary', 
                startrow=len(reports['aggregated_summary']['metadata']) + 1,
                index=False
            )
        
        # Export detailed summary
        if reports['detailed_summary']:
            # First write metadata
            reports['detailed_summary']['metadata'].to_excel(
                writer, sheet_name='detailed_report_summary', 
                index=False, header=False
            )
            
            # Then write data below it
            reports['detailed_summary']['data'].to_excel(
                writer, sheet_name='detailed_report_summary', 
                startrow=len(reports['detailed_summary']['metadata']) + 1,
                index=False
            )
        
        # Export aggregated by period
        if reports['aggregated_by_period'] is not None:
            reports['aggregated_by_period'].to_excel(
                writer, sheet_name='aggregated_report_by_period', 
                index=False
            )
        
        # Export team reports
        if reports['team_reports']:
            for team, report in reports['team_reports'].items():
                # Excel sheet names have a 31 character limit
                safe_team_name = str(team)[:31]
                report.to_excel(
                    writer, sheet_name=safe_team_name, 
                    index=False
                )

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
    
