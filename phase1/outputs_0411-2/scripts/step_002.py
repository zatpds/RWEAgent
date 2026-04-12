import os
import pandas as pd
from pathlib import Path
import numpy as np
from typing import Dict, List, Tuple
import re

def get_meps_file_info():
    """Extract information about MEPS files from the README."""
    readme_path = Path("data/README.md")
    if not readme_path.exists():
        return {}
    
    content = readme_path.read_text()
    
    # Define the mapping from the README
    year_mapping = {
        'H206': 2018, 'H207': 2018, 'H209': 2018,
        'H213': 2019, 'H214': 2019, 'H216': 2019,
        'H229': 2021, 'H231': 2021, 'H233': 2021,
        'H239': 2022, 'H241': 2022, 'H243': 2022
    }
    
    # Define categories with actual directory names
    categories = {
        1: "Medical Conditions",
        2: "Condition-Event Link", 
        3: "Office-Based Medical Provider Visits",
        4: "Outpatient Visits",
        5: "Emergency Room Visits", 
        6: "Internal versions of the Prescribed Medicines",  # Updated name
        7: "Hospital Inpatient Stays",
        8: "Home Health",
        9: "Full-Year Consolidate Data"  # Updated name
    }
    
    return year_mapping, categories

def validate_variable_exists(df: pd.DataFrame, var_name: str) -> bool:
    """Check if a variable exists in the dataframe."""
    return var_name in df.columns

def count_reserved_codes(series: pd.Series) -> int:
    """Count the number of reserved codes in a series."""
    if series.dtype == 'object':
        # Convert to numeric if possible
        series = pd.to_numeric(series, errors='coerce')
    
    reserved_codes = [-1, -7, -8, -10, -15]
    mask = series.isin(reserved_codes)
    return int(mask.sum())

def replace_reserved_codes(df: pd.DataFrame) -> pd.DataFrame:
    """Replace reserved codes with NaN."""
    df_copy = df.copy()
    reserved_codes = [-1, -7, -8, -10, -15]
    
    for col in df_copy.columns:
        if df_copy[col].dtype in ['int64', 'float64', 'object']:
            try:
                # Try to convert to numeric first to catch string representations
                temp_series = pd.to_numeric(df_copy[col], errors='coerce')
                mask = temp_series.isin(reserved_codes)
                df_copy.loc[mask, col] = np.nan
            except:
                # If conversion fails, continue with original series
                if df_copy[col].dtype in ['int64', 'float64']:
                    mask = df_copy[col].isin(reserved_codes)
                    df_copy.loc[mask, col] = np.nan
    
    return df_copy

def get_core_variables_by_category():
    """Define core variables needed for the study by category."""
    core_vars = {
        1: ["DUPERSID", "CONDIDX", "CCSR1X", "CCSR2X", "CCSR3X", "ICD10CDX"],  # Medical Conditions
        2: ["CONDIDX", "EVNTIDX", "LINKIDX", "EVENTYPE"],  # Condition-Event Link
        3: ["DUPERSID", "EVNTIDX"],  # Office-Based Visits
        4: ["DUPERSID", "EVNTIDX"],  # Outpatient Visits
        5: ["DUPERSID", "EVNTIDX"],  # Emergency Room Visits
        6: ["DUPERSID", "LINKIDX", "TC1", "TC2", "TC3"],  # Prescribed Medicines
        7: ["DUPERSID", "EVNTIDX"],  # Hospital Inpatient Stays
        8: ["DUPERSID", "EVNTIDX"],  # Home Health
        9: ["DUPERSID", "AGE21X", "SEX", "CHOLDX", "PERWT21F", "VARSTR", "VARPSU"]  # Full-Year Consolidated (using actual var names)
    }
    return core_vars

def create_validation_report():
    """Create a comprehensive validation report for all MEPS files."""
    year_mapping, categories = get_meps_file_info()
    
    # Get core variables for validation
    core_vars = get_core_variables_by_category()
    
    # Define the data directory structure
    base_dir = Path("data")
    validation_results = []
    
    for cat_num in range(1, 10):
        cat_name = categories[cat_num]
        cat_dir = base_dir / f"{cat_num} {cat_name}"
        
        if not cat_dir.exists():
            print(f"Directory does not exist: {cat_dir}")
            continue
            
        print(f"Processing category {cat_num}: {cat_name}")
        
        # Find all subdirectories (year-specific folders)
        year_dirs = [d for d in cat_dir.iterdir() if d.is_dir()]
        
        for year_dir in year_dirs:
            # Extract year identifier from folder name
            folder_name = year_dir.name.upper()  # Convert to uppercase to handle variations like 'H229f'
            
            # Match the prefix regardless of case
            matched_year = None
            for prefix, year in year_mapping.items():
                if folder_name.startswith(prefix.upper()):
                    matched_year = year
                    break
            
            if matched_year is not None:
                year = matched_year
                
                # Look for Excel files in the year directory
                excel_files = list(year_dir.glob("*.xlsx"))
                
                for excel_file in excel_files:
                    print(f"  Processing {excel_file.name} from {cat_name} ({year})")
                    
                    # Find corresponding schema file
                    schema_file = year_dir / "schema.txt"
                    
                    # Read the schema to get column names
                    schema_cols = set()
                    if schema_file.exists():
                        schema_content = schema_file.read_text()
                        
                        # Extract column names from the schema - looking for variable mappings
                        # Look for variable names in tables within the schema
                        var_matches = re.findall(r'\|\s*\*\*(\w+)\*\*\s*\|', schema_content)
                        schema_cols.update(var_matches)
                        
                        # Also look for regular variable names (without bold)
                        reg_var_matches = re.findall(r'\|\s*(\w+)\s*\|.*?\|.*?\|', schema_content)
                        schema_cols.update([v for v in reg_var_matches if len(v) >= 3 and v.isupper()])
                        
                        # Look for variables mentioned in the text
                        text_var_matches = re.findall(r'`(\w+)`', schema_content)
                        schema_cols.update([v for v in text_var_matches if len(v) >= 3])
                    
                    # Load the Excel file with specific columns if we know them
                    try:
                        if schema_cols:
                            # Try to read only the schema-defined columns to save memory
                            try:
                                df = pd.read_excel(excel_file, usecols=list(schema_cols), nrows=100)  # Read first 100 rows for validation
                            except ValueError:
                                # If some columns don't exist, read all columns and then validate
                                df = pd.read_excel(excel_file, nrows=100)
                        else:
                            df = pd.read_excel(excel_file, nrows=100)
                            
                        # Update core variables based on year-specific naming
                        core_vars_updated = update_core_variables_for_year(core_vars, year)
                        
                        # Check core variables for this category
                        for var in core_vars_updated[cat_num]:
                            exists = validate_variable_exists(df, var)
                            n_reserved = count_reserved_codes(df[var]) if var in df.columns else 0
                            pct_missing = (df[var].isna().sum() / len(df)) * 100 if var in df.columns else 100.0
                            
                            validation_results.append({
                                'year': year,
                                'category': cat_name,
                                'category_num': cat_num,
                                'file': excel_file.name,
                                'variable': var,
                                'exists': exists,
                                'dtype': str(df[var].dtype) if exists else 'N/A',
                                'n_reserved_codes': n_reserved,
                                'pct_missing': round(pct_missing, 2)
                            })
                        
                        # Also add info about schema-defined columns that might not be core variables
                        for col in df.columns:
                            if col not in core_vars_updated[cat_num]:  # Only add non-core variables
                                n_reserved = count_reserved_codes(df[col])
                                pct_missing = (df[col].isna().sum() / len(df)) * 100
                                
                                validation_results.append({
                                    'year': year,
                                    'category': cat_name,
                                    'category_num': cat_num,
                                    'file': excel_file.name,
                                    'variable': col,
                                    'exists': True,
                                    'dtype': str(df[col].dtype),
                                    'n_reserved_codes': n_reserved,
                                    'pct_missing': round(pct_missing, 2)
                                })
                                
                    except Exception as e:
                        print(f"Error processing {excel_file}: {str(e)}")
                        # Add entries showing that the file couldn't be processed
                        core_vars_updated = update_core_variables_for_year(core_vars, year)
                        for var in core_vars_updated[cat_num]:
                            validation_results.append({
                                'year': year,
                                'category': cat_name,
                                'category_num': cat_num,
                                'file': excel_file.name,
                                'variable': var,
                                'exists': False,
                                'dtype': 'ERROR',
                                'n_reserved_codes': 0,
                                'pct_missing': 100.0
                            })
    
    return pd.DataFrame(validation_results)

def update_core_variables_for_year(core_vars, year):
    """Update core variables to account for year-specific naming conventions."""
    updated_vars = {}
    for cat, vars_list in core_vars.items():
        updated_list = []
        for var in vars_list:
            # Handle year-specific suffixes for variables like AGE18X, AGE19X, etc.
            if 'AGExxX' in var:
                if year == 2018:
                    updated_list.append('AGE18X')
                elif year == 2019:
                    updated_list.append('AGE19X')
                elif year == 2021:
                    updated_list.append('AGE21X')
                elif year == 2022:
                    updated_list.append('AGE22X')
            elif 'PERWTxxF' in var:
                if year == 2018:
                    updated_list.append('PERWT18F')
                elif year == 2019:
                    updated_list.append('PERWT19F')
                elif year == 2021:
                    updated_list.append('PERWT21F')
                elif year == 2022:
                    updated_list.append('PERWT22F')
            else:
                updated_list.append(var)
        updated_vars[cat] = updated_list
    return updated_vars

# Run the validation
validation_df = create_validation_report()
print(f"Validation complete. Processed {len(validation_df)} variable entries.")
print("\nFirst few entries:")
print(validation_df.head(10))

# Save the validation results
output_path = "phase1_outputs/data/variable_validation.csv"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
validation_df.to_csv(output_path, index=False)
print(f"\nValidation results saved to {output_path}")

# Print summary statistics
print("\nValidation Summary:")
print("===================")
print(f"Total variable entries: {len(validation_df)}")
print(f"Variables that exist: {(validation_df['exists'] == True).sum()}")
print(f"Variables that don't exist: {(validation_df['exists'] == False).sum()}")

existing_vars = validation_df[validation_df['exists'] == True]
print(f"\nVariables with reserved codes > 0: {(existing_vars['n_reserved_codes'] > 0).sum()}")
print(f"Average percentage of missing values in existing variables: {existing_vars['pct_missing'].mean():.2f}%")

print(f"\nBy category:")
for cat in sorted(validation_df['category_num'].unique()):
    cat_data = validation_df[validation_df['category_num'] == cat]
    print(f"  Category {cat}: {len(cat_data)} entries")