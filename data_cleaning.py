import pandas as pd
import os
import re

base_dir = r"d:\Union_budget_analysis"
data_dir = os.path.join(base_dir, "data")

files = {
    "2023-2024": "2023-2024.xls",
    "2024-2025": "2024-2025.xlsx",
    "2025-2026": "2025-2026.xls"
}

def clean_string(val):
    if pd.isna(val):
        return ""
    # Replace non-breaking spaces (\xa0) and multiple spaces with a single standard space
    s = str(val).replace('\xa0', ' ').replace('\u00a0', ' ')
    s = re.sub(r'\s+', ' ', s)
    return s.strip()

def clean_numeric(val):
    if pd.isna(val):
        return 0.0
    # Convert to string and remove commas, spaces, dashes
    s = str(val).replace(',', '').replace(' ', '').strip()
    if s == '-' or s == '' or s == '...':
        return 0.0
    try:
        return float(s)
    except ValueError:
        return 0.0

def standardize_ministry_name(name):
    name = clean_string(name)
    # Mapping for minor inconsistencies
    mapping = {
        "Ministry of AYUSH": "Ministry of AYUSH",
        "Ministry of AYUSH\n": "Ministry of AYUSH",
        "Ministry of  AYUSH": "Ministry of AYUSH",
        "Ministry of Ayush": "Ministry of AYUSH",
        "Ministry of Chemicals and Fertilisers": "Ministry of Chemicals and Fertilisers",
        "Ministry of Chemicals and Fertilisers": "Ministry of Chemicals and Fertilisers",
        "Ministry of Development  of North Eastern Region": "Ministry of Development of North Eastern Region",
        "Ministry of Development  of North Eastern Region": "Ministry of Development of North Eastern Region",
        "Ministry of Food Processing Industries": "Ministry of Food Processing Industries",
        "Ministry of Food Processing Industries": "Ministry of Food Processing Industries",
        "Deparment of Space": "Department of Space",
        "Department of Space": "Department of Space",
        "The President, Parliament, Union Public Service Commission and the Secretariat  of the Vice President": 
            "The President, Parliament, Union Public Service Commission and the Secretariat of the Vice President",
        "The President, Parliament, Union Public Service Commission and the Secretariat  of the Vice President": 
            "The President, Parliament, Union Public Service Commission and the Secretariat of the Vice President",
    }
    # Standardize spaces first
    name = re.sub(r'\s+', ' ', name)
    return mapping.get(name, name)

def parse_budget_file(year, filename):
    path = os.path.join(data_dir, filename)
    xl = pd.ExcelFile(path)
    df = xl.parse("Sheet1")
    
    rows = []
    current_ministry = None
    
    # Data rows start at index 9
    for idx in range(9, len(df)):
        row = df.iloc[idx]
        val2 = row['Unnamed: 2']
        val3 = row['Unnamed: 3']
        rev = clean_numeric(row['Unnamed: 6'])
        cap = clean_numeric(row['Unnamed: 7'])
        tot = clean_numeric(row['Unnamed: 9'])
        page = clean_string(row['Unnamed: 12'])
        
        if pd.isna(val2) and pd.isna(val3):
            continue
            
        val2_str = clean_string(val2)
        # Check if val2 is a serial number of a department (e.g. "1.", "1.0", "1")
        is_serial = re.match(r'^\d+\.?0?$', val2_str) is not None
        
        if is_serial:
            dept_name = clean_string(val3)
            rows.append({
                "Year": year,
                "Type": "Department",
                "Name": dept_name,
                "Serial_No": val2_str,
                "Parent_Ministry": current_ministry,
                "Revenue_Allocation": rev,
                "Capital_Allocation": cap,
                "Total_Allocation": tot,
                "Page_No": page
            })
        else:
            current_ministry = standardize_ministry_name(val2_str)
            # Add ministry row
            rows.append({
                "Year": year,
                "Type": "Ministry",
                "Name": current_ministry,
                "Serial_No": "",
                "Parent_Ministry": current_ministry,
                "Revenue_Allocation": rev,
                "Capital_Allocation": cap,
                "Total_Allocation": tot,
                "Page_No": page
            })
            
    return pd.DataFrame(rows)

all_data = []
for year, filename in files.items():
    print(f"Parsing year {year} from {filename}...")
    df_year = parse_budget_file(year, filename)
    all_data.append(df_year)
    print(f"Extracted {len(df_year)} rows (Ministries + Departments).")

master_df = pd.concat(all_data, ignore_index=True)

# Save the combined raw master dataset
master_path = os.path.join(data_dir, "union_budget_master.csv")
master_df.to_csv(master_path, index=False, encoding='utf-8-sig')
print(f"\nSaved master dataset to {master_path} (Shape: {master_df.shape})")

# Let's clean the master dataset: 
# - Remove duplicate rows (if any)
master_df_dedup = master_df.drop_duplicates()
print(f"Rows after removing duplicates: {len(master_df_dedup)} (original: {len(master_df)})")

# Save cleaned dataset as clean_budget.csv
clean_path = os.path.join(data_dir, "clean_budget.csv")
master_df_dedup.to_csv(clean_path, index=False, encoding='utf-8-sig')
print(f"Saved cleaned dataset to {clean_path}")

# Print out a summary of the cleaning process
print("\n--- Data Cleaning Summary ---")
print(f"Total entries: {len(master_df_dedup)}")
print(f"Years covered: {master_df_dedup['Year'].unique().tolist()}")
print(f"Total Ministries: {len(master_df_dedup[master_df_dedup['Type'] == 'Ministry']['Name'].unique())}")
print(f"Total Departments: {len(master_df_dedup[master_df_dedup['Type'] == 'Department']['Name'].unique())}")
print(f"Sum of Total Allocations across years (Rs. Crores):")
print(master_df_dedup[master_df_dedup['Type'] == 'Ministry'].groupby('Year')['Total_Allocation'].sum())
