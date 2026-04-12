import pandas as pd
import numpy as np
import os
from pathlib import Path
import re

def create_comprehensive_data_dictionary():
    """Create a comprehensive data dictionary from all schema files."""
    
    # Define the directory structure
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

    def extract_detailed_info_from_schema(schema_path):
        """Extract detailed variable information from schema file."""
        with open(schema_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Extract variable descriptions from markdown tables
        var_descriptions = {}
        
        # Look for markdown tables containing variable info
        table_pattern = r'\|\s*(Variable|Variable Name|变量名)\s*\|.*?\|(?:\n\|.*?\|)+'
        tables = re.findall(table_pattern, content, re.IGNORECASE)
        
        # More targeted approach - look for lines with variable patterns
        lines = content.split('\n')
        for line in lines:
            # Look for | VARNAME | Description | pattern
            match = re.search(r'\|\s*\*{0,2}([A-Z][A-Z0-9_]+)\*{0,2}\s*\|\s*(.*?)\s*\|', line)
            if match:
                var_name = match.group(1).strip('*')
                description = match.group(2).strip()
                if var_name and len(description) > 0 and description != 'Label':
                    var_descriptions[var_name] = description
        
        # Also look for standalone variable definitions
        standalone_pattern = r'^([A-Z][A-Z0-9_]{1,20})\s*:\s*(.+)$'
        for line in lines:
            match = re.match(standalone_pattern, line.strip())
            if match:
                var_name = match.group(1)
                description = match.group(2)
                var_descriptions[var_name] = description
        
        return var_descriptions

    # Collect all variable information
    all_variables = []
    
    for cat_dir, cat_name in categories:
        cat_path = os.path.join(data_dir, cat_dir)
        
        if not os.path.exists(cat_path):
            continue
        
        # Process each year's subdirectories
        for subdir in os.listdir(cat_path):
            subdir_path = os.path.join(cat_path, subdir)
            if os.path.isdir(subdir_path):
                schema_path = os.path.join(subdir_path, "schema.txt")
                
                if os.path.exists(schema_path):
                    # Determine year from directory name
                    year = None
                    for prefix, yr in year_mapping.items():
                        if subdir.upper().startswith(prefix.upper()):
                            year = yr
                            break
                    
                    if year is None:
                        # Default to looking at the first part of the directory name
                        for prefix, yr in year_mapping.items():
                            if subdir.upper() in prefix or prefix in subdir.upper():
                                year = yr
                                break
                    
                    # Extract detailed info
                    var_descriptions = extract_detailed_info_from_schema(schema_path)
                    
                    # Add to collection
                    for var_name, description in var_descriptions.items():
                        all_variables.append({
                            'variable': var_name,
                            'category': cat_name,
                            'year': year,
                            'description': description,
                            'source_file': subdir,
                            'full_path': schema_path
                        })
    
    # Create DataFrame
    df_dict = pd.DataFrame(all_variables)
    
    # Remove duplicates by taking the first occurrence
    df_dict = df_dict.drop_duplicates(subset=['variable', 'category', 'year'])
    
    # Add method contract compliance notes for key variables
    key_variables = [
        'DUPERSID', 'CONDIDX', 'EVNTIDX', 'LINKIDX', 
        'PERWT18F', 'PERWT19F', 'PERWT21F', 'PERWT22F',
        'CHOLDX', 'CCSR1X', 'CCSR2X', 'CCSR3X', 'ICD10CDX',
        'EVENTYPE', 'AGE18X', 'AGE19X', 'AGE21X', 'AGE22X',
        'VARSTR', 'VARPSU', 'DIABDX_M18', 'HAVEUS42', 'POVCAT18',
        'INSCOV18', 'MARRY18X', 'RACETHX', 'SEX'
    ]
    
    df_dict['is_key_variable'] = df_dict['variable'].isin(key_variables)
    df_dict['method_contract_role'] = df_dict['variable'].apply(
        lambda x: get_method_contract_role(x) if x in key_variables else ''
    )
    
    return df_dict

def get_method_contract_role(variable):
    """Get the method contract role for key variables."""
    roles = {
        'DUPERSID': 'Person identifier, primary join key across all files',
        'CONDIDX': 'Condition identifier, links Conditions to Link file',
        'EVNTIDX': 'Event identifier, links Link file to Event files',
        'LINKIDX': 'Link identifier, specifically for medication linkage',
        'PERWT18F': 'Person weight for 2018, used for population estimates',
        'PERWT19F': 'Person weight for 2019, used for population estimates',
        'PERWT21F': 'Person weight for 2021, used for population estimates',
        'PERWT22F': 'Person weight for 2022, used for population estimates',
        'CHOLDX': 'High cholesterol diagnosis flag (1=diagnosed)',
        'CCSR1X': 'CCSR diagnostic code (first of up to 3)',
        'CCSR2X': 'CCSR diagnostic code (second of up to 3)',
        'CCSR3X': 'CCSR diagnostic code (third of up to 3)',
        'ICD10CDX': 'ICD-10 diagnostic code',
        'EVENTYPE': 'Event type code (1=office, 2=outpatient, 3=ER, 4=inpatient, 7=home health, 8=meds)',
        'AGE18X': 'Age at end of 2018',
        'AGE19X': 'Age at end of 2019',
        'AGE21X': 'Age at end of 2021',
        'AGE22X': 'Age at end of 2022',
        'VARSTR': 'Variance estimation stratum',
        'VARPSU': 'Variance estimation PSU',
        'DIABDX_M18': 'Diabetes diagnosis flag',
        'HAVEUS42': 'Usual source of care flag',
        'POVCAT18': 'Poverty category',
        'INSCOV18': 'Insurance coverage status',
        'MARRY18X': 'Marital status',
        'RACETHX': 'Race/ethnicity',
        'SEX': 'Gender'
    }
    return roles.get(variable, 'Key variable')

# Create the comprehensive data dictionary
df_data_dict = create_comprehensive_data_dictionary()

# Save the data dictionary
output_path = "phase1_outputs/data_dictionary.csv"
df_data_dict.to_csv(output_path, index=False)

print(f"Comprehensive data dictionary created with {len(df_data_dict)} entries")
print(f"Saved to {output_path}")

# Display summary
print("\nSummary by category:")
print(df_data_dict['category'].value_counts())

print("\nKey variables identified:")
key_vars = df_data_dict[df_data_dict['is_key_variable'] == True]
print(key_vars[['variable', 'category', 'method_contract_role']].drop_duplicates('variable'))

# Create a markdown version for easier reading
md_content = """# MEPS High Cholesterol Treatment Patterns Study - Data Dictionary

This data dictionary describes all variables used in the MEPS high cholesterol treatment patterns study (AHRQ Statistical Brief #566 replication).

## Summary
- Total variables: {}
- Study years: 2018, 2019, 2021, 2022
- Data categories: Medical Conditions, Condition-Event Link, Office-Based Visits, Outpatient Visits, Emergency Room Visits, Prescribed Medicines, Hospital Inpatient Stays, Home Health, Full-Year Consolidated

## Key Variables (per Method Contract)
These variables play critical roles in the analysis and must be handled according to the method contract:

""".format(len(df_data_dict))

# Add key variables section
for _, row in key_vars[['variable', 'method_contract_role']].drop_duplicates('variable').iterrows():
    md_content += f"- `{row['variable']}`: {row['method_contract_role']}\n"

md_content += "\n## All Variables by Category\n\n"

# Add all variables grouped by category
for category in sorted(df_data_dict['category'].unique()):
    md_content += f"### {category}\n\n"
    cat_vars = df_data_dict[df_data_dict['category'] == category]
    
    for _, row in cat_vars.iterrows():
        years_str = str(row['year']) if pd.notna(row['year']) else 'Multiple'
        md_content += f"- `{row['variable']}` ({years_str}): {row['description']}\n"
    
    md_content += "\n"

# Save markdown version
md_output_path = "phase1_outputs/data_dictionary.md"
with open(md_output_path, 'w', encoding='utf-8') as f:
    f.write(md_content)

print(f"\nMarkdown data dictionary also created and saved to {md_output_path}")