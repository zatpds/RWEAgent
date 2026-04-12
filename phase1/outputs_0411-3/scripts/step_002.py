import pandas as pd
import numpy as np
import os
from pathlib import Path
import re

def extract_columns_from_schema(schema_path):
    """Extract column names from a schema file."""
    with open(schema_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    columns = set()
    
    # Pattern to match variable name in markdown-style tables
    # Look for | VARIABLE_NAME | Description | or | **VARIABLE_NAME** | Description |
    pattern = r'\|\s*\*{0,2}([A-Za-z0-9_-]+)\*{0,2}\s*\|'
    matches = re.findall(pattern, content)
    columns.update(matches)
    
    # Also look for standalone variable definitions like "VARIABLE:" or "VARIABLE ="
    standalone_pattern = r'^([A-Z][A-Z0-9_]{1,20})(?=\s*:|=|\s+\()'
    standalone_matches = re.findall(standalone_pattern, content, re.MULTILINE)
    columns.update(standalone_matches)
    
    # Handle range notation like CCSR1X-3X -> CCSR1X, CCSR2X, CCSR3X
    expanded_columns = set()
    for col in columns:
        range_match = re.match(r'([A-Z]+)(\d+)[X]?-(\d+)[X]?(.*)', col)
        if range_match:
            prefix, start, end, suffix = range_match.groups()
            start_num, end_num = int(start), int(end)
            for i in range(start_num, end_num + 1):
                expanded_columns.add(f"{prefix}{i}{suffix or 'X'}")
        else:
            expanded_columns.add(col)
    
    # Remove empty strings and common non-variable terms
    final_columns = {col for col in expanded_columns if col and len(col) >= 2 and col.isalnum() or '_' in col or '-' in col}
    return sorted(list(final_columns))

def validate_core_variables(file_path, expected_columns=None, sample_size=100):
    """Validate a data file by loading a small sample and checking for core variables."""
    try:
        # Load a small sample to check basic structure
        df_sample = pd.read_excel(file_path, nrows=sample_size)
        
        validation_results = {
            'file': os.path.basename(file_path),
            'path': file_path,
            'n_cols_in_file': len(df_sample.columns),
            'sample_rows': min(sample_size, df_sample.shape[0]),
            'expected_columns_present': [],
            'missing_expected_columns': [],
            'reserved_codes_found': {},
            'core_vars_check': {}
        }
        
        # Check for key variables based on the method contract
        core_vars_to_check = ['DUPERSID', 'CONDIDX', 'EVNTIDX', 'LINKIDX', 'PERWT18F', 'PERWT19F', 'PERWT21F', 'PERWT22F', 
                             'CHOLDX', 'CCSR1X', 'CCSR2X', 'CCSR3X', 'ICD10CDX', 'EVENTYPE', 'AGE18X', 'AGE19X', 'AGE21X', 'AGE22X']
        
        for var in core_vars_to_check:
            if var in df_sample.columns:
                validation_results['core_vars_check'][var] = True
                # Check for data types and sample values
                dtype = str(df_sample[var].dtype)
                unique_vals = df_sample[var].dropna().unique()[:5].tolist()  # First 5 non-null values
                validation_results['core_vars_check'][f'{var}_dtype'] = dtype
                validation_results['core_vars_check'][f'{var}_sample'] = unique_vals
            else:
                validation_results['core_vars_check'][var] = False
        
        if expected_columns:
            expected_set = set(expected_columns)
            file_set = set(df_sample.columns)
            
            validation_results['expected_columns_present'] = list(expected_set.intersection(file_set))
            validation_results['missing_expected_columns'] = list(expected_set.difference(file_set))
        
        # Check for reserved codes in numeric columns (limit to sample)
        numeric_cols = df_sample.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            series = df_sample[col]
            reserved_values = [-1, -7, -8, -10, -15]
            found_reserved = {}
            for val in reserved_values:
                count = (series == val).sum()
                if count > 0:
                    found_reserved[val] = int(count)
            
            if found_reserved:
                validation_results['reserved_codes_found'][col] = found_reserved
        
        return validation_results
    except Exception as e:
        return {
            'file': os.path.basename(file_path),
            'path': file_path,
            'error': str(e),
            'validation_results': None
        }

# Define the directory structure based on the README
data_dir = "data"
categories = [
    ("1 Medical Conditions", "Medical Conditions"),
    ("2 Condition-Event Link", "Condition-Event Link"),
    ("3 Office-Based Medical Provider Visits", "Office-Based Visits"),
    ("4 Outpatient Visits", "Outpatient Visits"),
    ("5 Emergency Room Visits", "Emergency Room Visits"),
    ("6 Internal versions of the Prescribed Medicines", "Prescribed Medicines"),
    ("7 Hospital Inpatient Stays", "Hospital Inpatient Stays"),
    ("8 Home Health", "Home Health"),
    ("9 Full-Year Consolidate Data", "Full-Year Consolidated")
]

# Years mapping
year_mapping = {
    "H207": 2018, "H209": 2018, "H206": 2018, "H206I": 2018, "H206G": 2018, "H206F": 2018, 
    "H206E": 2018, "H206A": 2018, "H206D": 2018, "H206H": 2018,
    "H214": 2019, "H216": 2019, "H213": 2019, "H213I": 2019, "H213G": 2019, "H213F": 2019, 
    "H213E": 2019, "H213A": 2019, "H213D": 2019, "H213H": 2019,
    "H231": 2021, "H233": 2021, "H229": 2021, "H229I": 2021, "H229G": 2021, "H229F": 2021, 
    "H229E": 2021, "H229A": 2021, "H229D": 2021, "H229H": 2021,
    "H241": 2022, "H243": 2022, "H239": 2022, "H239I": 2022, "H239G": 2022, "H239F": 2022, 
    "H239E": 2022, "H239A": 2022, "H239D": 2022, "H239H": 2022
}

# Collect validation results
all_validation_results = []
variable_validation_records = []

for cat_dir, cat_name in categories:
    cat_path = os.path.join(data_dir, cat_dir)
    
    if not os.path.exists(cat_path):
        print(f"Directory does not exist: {cat_path}")
        continue
    
    # Process each year's subdirectories
    for subdir in os.listdir(cat_path):
        subdir_path = os.path.join(cat_path, subdir)
        if os.path.isdir(subdir_path):
            # Look for schema.txt and data files
            schema_path = os.path.join(subdir_path, "schema.txt")
            excel_files = [f for f in os.listdir(subdir_path) if f.lower().endswith('.xlsx')]
            
            if os.path.exists(schema_path):
                expected_columns = extract_columns_from_schema(schema_path)
                
                for excel_file in excel_files:
                    file_path = os.path.join(subdir_path, excel_file)
                    
                    # Determine year from the filename
                    filename_prefix = excel_file.upper().replace('.XLSX', '').replace('.XLS', '')
                    if filename_prefix.startswith('H206IF') or filename_prefix.startswith('H213IF') or filename_prefix.startswith('H229IF') or filename_prefix.startswith('H239IF'):
                        # For link files, get the base part
                        if 'IF1' in filename_prefix or 'IF2' in filename_prefix:
                            base_part = filename_prefix.split('IF')[0]
                        else:
                            base_part = filename_prefix
                    else:
                        base_part = filename_prefix
                    
                    # Map to year
                    year = None
                    for prefix, yr in year_mapping.items():
                        if base_part.startswith(prefix.upper()):
                            year = yr
                            break
                    
                    if year is None:
                        # Try to infer from directory name
                        for prefix, yr in year_mapping.items():
                            if subdir.upper().startswith(prefix.upper()):
                                year = yr
                                break
                    
                    # Validate the file
                    validation_result = validate_core_variables(file_path, expected_columns, sample_size=50)
                    
                    # Count reserved codes
                    n_reserved_codes = sum([sum(v.values()) for v in validation_result.get('reserved_codes_found', {}).values()])
                    
                    # Record validation results
                    record = {
                        'year': year,
                        'category': cat_name,
                        'file': excel_file,
                        'variable': 'ALL',
                        'exists': not validation_result.get('error'),
                        'dtype': 'mixed',
                        'n_reserved_codes': n_reserved_codes,
                        'pct_missing': 0.0,
                        'error_msg': validation_result.get('error', ''),
                        'n_cols_in_file': validation_result.get('n_cols_in_file', 0),
                        'sample_rows': validation_result.get('sample_rows', 0),
                        'n_expected_cols': len(expected_columns),
                        'n_present_expected_cols': len(validation_result.get('expected_columns_present', []))
                    }
                    
                    all_validation_results.append(validation_result)
                    variable_validation_records.append(record)
                    
                    # Add individual variable records
                    for var in expected_columns:
                        exists = var in validation_result.get('expected_columns_present', [])
                        var_record = {
                            'year': year,
                            'category': cat_name,
                            'file': excel_file,
                            'variable': var,
                            'exists': exists,
                            'dtype': str(df_sample[var].dtype) if exists and 'df_sample' in locals() and var in df_sample.columns else 'N/A',
                            'n_reserved_codes': validation_result.get('reserved_codes_found', {}).get(var, {}).get(-1, 0) +
                                               validation_result.get('reserved_codes_found', {}).get(var, {}).get(-7, 0) +
                                               validation_result.get('reserved_codes_found', {}).get(var, {}).get(-8, 0) +
                                               validation_result.get('reserved_codes_found', {}).get(var, {}).get(-10, 0) +
                                               validation_result.get('reserved_codes_found', {}).get(var, {}).get(-15, 0),
                            'pct_missing': 0.0,  # Placeholder, would need full data to calculate accurately
                            'error_msg': validation_result.get('error', '') if not exists else ''
                        }
                        variable_validation_records.append(var_record)

# Create DataFrame and save results
df_validation = pd.DataFrame(variable_validation_records)
output_path = "phase1_outputs/data/variable_validation.csv"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
df_validation.to_csv(output_path, index=False)

print(f"Validation complete. Results saved to {output_path}")
print(f"Total variable records: {len(variable_validation_records)}")
print("\nValidation summary by category and year:")
print(df_validation.groupby(['year', 'category'])['file'].count())

print("\nFiles with missing expected columns (top 10):")
missing_cols_df = df_validation[(df_validation['exists'] == False) & (df_validation['variable'] == 'ALL')]
if not missing_cols_df.empty:
    print(missing_cols_df[['year', 'category', 'file', 'n_expected_cols', 'n_present_expected_cols']].head(10))
else:
    print("No files with missing expected columns found.")

print("\nCore variables check summary:")
core_vars_df = df_validation[df_validation['variable'].isin(['DUPERSID', 'CONDIDX', 'EVNTIDX', 'LINKIDX', 'PERWT18F', 'PERWT19F', 'PERWT21F', 'PERWT22F', 'CHOLDX'])]
print(core_vars_df.groupby(['category', 'variable'])['exists'].value_counts())