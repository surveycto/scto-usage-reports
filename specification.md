# Python Script to aggregate usage reports

# Goal

Merge and aggregate server usage reports across multiple usage periods to assess an account's need for recurring submissions. The aggregation can also reveal seasonality in the distribution of data.

# Prompt

I would like you to generate a Python script for me that merges SurveyCTO server usage reports and generates certain statistics based on that data. First, please assess my instructions and provide me with feedback on making them more clear.

## Background

The SurveyCTO data collection platform allows users to export monthly aggregated usage reports. There are two types of reports:

1. Aggregated reports. These contain usage data aggregated to the team level for a period.  
2. Detailed reports.These contain data aggregated to the form level for a period. The team for a form is also noted.

## Report description

Both report types provide a breakdown of Allocated space (MB), Mobile submissions, and Web submissions. The submissions are form submissions which are limited on the SurveyCTO platform to a monthly recurring allowance, outside additional purchases. This breakdown is by team, if the user's service has teams added to it (otherwise, there will be just one entry for a single team). 

Here is an example of an aggregated report.

| Top-level group | Team | Team Reference Code | Allocated space (MB) | Mobile submissions | Web submissions |
| :---- | :---- | :---- | :---- | :---- | :---- |
| India | India |  | 2267.3 | 7077 | 0 |
| South Africa | South Africa |  | 106.9 | 111 | 0 |
| Tanzania | Tanzania |  | 85.4 | 502 | 58 |
| Nepal | Nepal |  | 23.8 | 513 | 38 |
| Laos | Laos |  | 2.9 | 17 | 0 |
| Cambodia | Cambodia |  | 0.6 | 1 | 1 |
| Vietnam | Vietnam |  | 0.002 | 0 | 1 |

Detailed reports look very similar, except that they have form IDs as the focus (and still include teams for reference, if used). Here's an example:

| Object type | Object ID | Top-level group | Team | Team Reference Code | Allocated space (MB) | Mobile submissions | Web submissions |
| :---- | :---- | :---- | :---- | :---- | :---- | :---- | :---- |
| Form | ST2\_Tool\_Grade1\_UP | India | India |  | 89.7 | 49 | 0 |
| Form | ST4\_Tool\_Grade2\_UP | India | India |  | 73.3 | 44 | 0 |
| Form | Teacher\_Interview\_Tool\_GSF\_Baseline\_TZ\_2025 | Tanzania | Tanzania |  | 72.8 | 8 | 0 |
| Form | classroom\_observation | South Africa | South Africa |  | 71.7 | 18 | 0 |

## Input file naming convention

Here's an example report file name;

 roomtoread\_aggregated\_report\_April\_4\_2025\_to\_May\_1\_2025.csv

It will be important to understand the format.

* "roomtoread" \= the server name.  
* "aggegated\_report" \= as opposed to "detailed\_report".  
* "April\_4\_2025" and "May\_1\_2025" \= the range of dates for the usage period reported on.

## File ingestion

When the Python script runs, it will import all CSV files in the current folder location which match the above naming convention. They must include the correct headers as well (as shown in the tables under the "Report description" heading, so these should be validated.

If any CSV files are not included, the script should print the reasons why in the terminal while listing those files.

## Output

I'll explain the outputs I want here. I am agnostic as to the calculations required to get here.

### Output Options

I would like to provide two output options:

1. CSV file outputs with a CSV file per report. No dates, timestamps, or identifiers should be included in the naming convention.  
2. An XLSX file output with a single Excel workbook with each report on a dedicated sheet within the workbook.

This should be a parameterized option inside the script, offered via an argument.

The script should overwrite both CSV and XLSX files if one exists of the same name.

### Output 1: Aggregated Summary (sheet 1\)

In A1, print "Aggregated Report Summary" in bold. 

In A2, print "Date range:". In B2, print MM/DD/YYYY \- MM/DD/YYYY, where the first date is the date of the first report that's imported and the second date is the date of the last report. For example, "Date range: 01/12/2024 \- 04/30/2025".

In Cell A4, print "Mobile Submissions". In B4, add the sum of all Mobile submissions across all reports.

In Cell A5, print "Web Submissions". In B5, add the sum of all Web submissions across all reports.

In Cell A6, print "All Submissions". In B6, add the sum of all Mobile \+ Web submissions across all reports.

This sheet or CSV file is named "aggregated\_report\_summary".

### Output 2: Detailed Summary (sheet 2\)

In A1, print "Detailed Report Summary" in bold. 

In A2, print "Date range:". In B2, print MM/DD/YYYY \- MM/DD/YYYY, where the first date is the date of the first report that's imported and the second date is the date of the last report. For example, "Date range: 01/12/2024 \- 04/30/2025".

From Cell A4 downwards, create a table where the usage figures per team are tallied from across all detailed reports. The table should have these columns:

* "Form ID". This should be a sorted, alphabetically ordered list of the values from the "Object ID" column in the source.  
* "Top-level group". This should be directly copied with the value from the most recent report.  
* "Team". This should be directly copied with the value from the most recent report.  
* "Team Reference Code". This should be directly copied with the value from the most recent report.  
* "Allocated space (MB)". This should be directly copied with the value from the most recent report.  
* "Mobile submissions". This is the sum of Mobile submission values from across reports with the same Object ID value.  
* "Web submissions". This is the sum of Web submission values from across reports with the same Object ID value.  
* "All Submissions". This is the sum of Mobile and Web submissions. You need to calculate and add this.

Note that an Object ID may not appear throughout the reports but include all of them regardless.

This sheet or CSV file is named "detailed\_report\_summary".

### Output 3: Aggregated report merge and summary (sheet 3\)

In A1, print "Aggregated Report by Period" in bold. 

In A2, print "Date range:". In B2, print MM/DD/YYYY \- MM/DD/YYYY, where the first date is the date of the first report that's imported and the second date is the date of the last report. For example, "Date range: 01/12/2024 \- 04/30/2025".

From B4 downwards, I would like all of the aggregated reports merged and summarized across the time periods in the supplied files and presented in a table. It should have these headers:

* Period Start Date: The first date in the CSV file name. Store these values in MM/DD/YYYY format.  
* Period End Date: The second date in the CSV file name. Store these values in MM/DD/YYYY format.  
* Allocated space (MB): The value per period from each report.  
* Mobile submissions: The value per period from each report.  
* Web submissions: The value per period from each report.

In this report, the values across teams should be added up (if multiple teams were present) so that there is one value for Allocated space, Mobile submissions, and Web submissions for a given monthly reporting period. This is redundant if a server has only one team.

The sheet or CSV file is named "aggregated\_report\_by\_period".

### Output type 4: Team aggregated reports (sheets 4\)

The second report type is really a series of reports. If there is more than one team listed, generate a report per team with the same sort of content as in output 3 for each team with the same columns. 

If a team does not appear throughout, include it regardless and just report 0 in columns for that period.

Skip this step if there is only one team.

The sheet names here should be named in this format:

"Team\_" \+ \[lowercase team names with spaces swapped out for underscores\]

Here's an example of team-specific output type 4:

team\_south\_africa

Team reports in this series should be added to the XLSX output in alphabetical order.

## Running the script

The script will be named scto-usage-reports.py and default, it will take the current terminal folder location so the location of all CSV report files to import and usage. 

Optionally, if a folder location is specified after the script file name, use that as the directory to import CSV files from.

Lastly, support an argument "exportformat" that takes "csv" and "xslx" as inputs. Make "xlsx" the default if no argument is supplied.

## Edge cases

Add error messaging for CSV file content that's not expected. The script should stop and explain why when it is not possible to proceed.

## Deal with zip files

Usage reports are distributed in zip files. As a convenience, before the rest of the script runs, if any zip files which are less 50kb in size and include "\_usage\_reports\_" in the file name, unzip them all and then continue with the process of identifying, validating, and important CSV files as per the remainder of the specification.

## General guidelines for Excel formatting

When generating the Excel workbook:

* Use bold formatting for report titles and section headers  
* Auto-adjust column widths to fit content   
* Freeze the header row in each sheet for easier scrolling  
* Apply a light header background color (e.g., light gray) to distinguish headers  
* Right-align numeric columns and center column headers