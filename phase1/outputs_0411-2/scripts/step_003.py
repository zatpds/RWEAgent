import pandas as pd
import numpy as np
from pathlib import Path
import json

def create_comprehensive_data_dictionary():
    """Create a comprehensive data dictionary from validation results."""
    
    # Load the validation results
    validation_df = pd.read_csv("phase1_outputs/data/variable_validation.csv")
    
    # Group by variable to get summary information
    variable_summary = validation_df.groupby('variable').agg({
        'year': lambda x: sorted(list(set(x))),
        'category': lambda x: ', '.join(sorted(list(set(x)))),
        'category_num': lambda x: sorted(list(set(x))),
        'exists': 'sum',
        'n_reserved_codes': 'sum',
        'pct_missing': 'mean'
    }).reset_index()
    
    # Rename columns for clarity
    variable_summary.rename(columns={
        'year': 'years_present',
        'category': 'categories',
        'category_num': 'category_numbers',
        'exists': 'presence_count',
        'n_reserved_codes': 'total_reserved_codes',
        'pct_missing': 'avg_pct_missing'
    }, inplace=True)
    
    # Calculate presence rate (how many times out of possible occurrences)
    # For each variable, calculate how often it exists across all possible file/yr combinations
    all_combinations = validation_df.groupby(['category_num', 'year']).size().reset_index(name='count')
    total_possible = len(all_combinations)  # This gives us the total possible occurrences per variable
    
    # For each variable, count how many times it actually exists
    existence_by_var = validation_df[validation_df['exists'] == True].groupby('variable').size().reset_index(name='actual_existence')
    variable_summary = variable_summary.merge(existence_by_var, on='variable', how='left')
    variable_summary['actual_existence'] = variable_summary['actual_existence'].fillna(0)
    variable_summary['presence_rate'] = (variable_summary['actual_existence'] / total_possible * 100).round(2)
    
    # Sort by variable name
    variable_summary.sort_values('variable', inplace=True)
    
    # Create detailed descriptions based on categories
    category_descriptions = {
        1: "Medical Conditions - Contains condition-level data including diagnoses",
        2: "Condition-Event Link - Links conditions to events using CONDIDX and EVNTIDX",
        3: "Office-Based Medical Provider Visits - Clinic/office-based healthcare visits",
        4: "Outpatient Visits - Hospital outpatient department visits",
        5: "Emergency Room Visits - Emergency department visits",
        6: "Prescribed Medicines - Prescription drug information",
        7: "Hospital Inpatient Stays - Inpatient hospital stays",
        8: "Home Health - Home health care services",
        9: "Full-Year Consolidated - Person-level demographic and health status data"
    }
    
    # Create a more detailed data dictionary with descriptions based on variable names
    def get_variable_description(var_name):
        """Generate a description for a variable based on its name."""
        var_lower = var_name.lower()
        
        # Common variable patterns in MEPS
        if 'age' in var_lower:
            return "Age-related variable"
        elif 'sex' in var_lower:
            return "Sex/gender variable"
        elif 'chold' in var_lower:
            return "High cholesterol diagnosis flag"
        elif 'perwt' in var_lower:
            return "Person weight for survey sampling"
        elif 'varstr' in var_lower or 'varpsu' in var_lower:
            return "Variance estimation variables for complex survey design"
        elif 'dupersid' in var_lower:
            return "Unique person identifier"
        elif 'condidx' in var_lower:
            return "Condition identifier"
        elif 'evntidx' in var_lower:
            return "Event identifier"
        elif 'linkidx' in var_lower:
            return "Link identifier for connecting records"
        elif 'eventype' in var_lower:
            return "Event type code (1=office-based, 2=outpatient, 3=ER, 4=inpatient)"
        elif 'tc1' in var_lower or 'tc2' in var_lower or 'tc3' in var_lower:
            return "Therapeutic class codes for prescription drugs"
        elif 'ccsr' in var_lower:
            return "Clinical Classification Software Refined diagnostic categories"
        elif 'icd10cdx' in var_lower:
            return "ICD-10-CM diagnostic code"
        elif 'panel' in var_lower:
            return "Survey panel identifier"
        elif 'povcat' in var_lower:
            return "Poverty category variable"
        elif 'inscov' in var_lower:
            return "Insurance coverage variable"
        else:
            return "General variable"
    
    # Add descriptions
    variable_summary['description'] = variable_summary['variable'].apply(get_variable_description)
    
    # Select and reorder columns for final output
    final_cols = [
        'variable', 
        'description',
        'years_present',
        'categories', 
        'presence_rate',
        'total_reserved_codes',
        'avg_pct_missing',
        'actual_existence'
    ]
    
    data_dict_df = variable_summary[final_cols].copy()
    
    return data_dict_df, validation_df

# Create the data dictionary
data_dict_df, validation_df = create_comprehensive_data_dictionary()

# Save the data dictionary
output_path = "phase1_outputs/data_dictionary.csv"
data_dict_df.to_csv(output_path, index=False)
print(f"Comprehensive data dictionary saved to {output_path}")

# Create a markdown version for easier reading
md_output_path = "phase1_outputs/data_dictionary.md"
with open(md_output_path, 'w') as f:
    f.write("# MEPS Data Dictionary - High Cholesterol Treatment Patterns Study\n\n")
    f.write("## Overview\n")
    f.write("- Total unique variables: {}\n".format(len(data_dict_df)))
    f.write("- Variables present across all categories: {}\n".format(len(data_dict_df[data_dict_df['presence_rate'] == 100])))
    f.write("- Variables with reserved codes: {}\n\n".format(len(data_dict_df[data_dict_df['total_reserved_codes'] > 0])))
    
    f.write("## Variable Descriptions\n\n")
    f.write("| Variable | Description | Categories Present | Years Present | Presence Rate (%) | Reserved Codes |\n")
    f.write("|----------|-------------|-------------------|---------------|------------------|----------------|\n")
    
    for _, row in data_dict_df.iterrows():
        f.write(f"| {row['variable']} | {row['description']} | {row['categories']} | {row['years_present']} | {row['presence_rate']} | {row['total_reserved_codes']} |\n")

print(f"Markdown data dictionary saved to {md_output_path}")

# Show summary statistics
print("\nData Dictionary Summary:")
print(f"- Total unique variables: {len(data_dict_df)}")
print(f"- Variables present across all categories: {len(data_dict_df[data_dict_df['presence_rate'] == 100])}")
print(f"- Variables with reserved codes: {len(data_dict_df[data_dict_df['total_reserved_codes'] > 0])}")
print(f"- Variables with >50% missing data: {len(data_dict_df[data_dict_df['avg_pct_missing'] > 50])}")

print("\nTop 10 most frequently occurring variables:")
top_vars = data_dict_df.nlargest(10, 'actual_existence')[['variable', 'actual_existence', 'presence_rate']]
print(top_vars)

print("\nTop 10 variables with most reserved codes:")
top_reserved = data_dict_df.nlargest(10, 'total_reserved_codes')[['variable', 'total_reserved_codes', 'avg_pct_missing']]
print(top_reserved)

# Save the validation DataFrame with additional insights
validation_insight_path = "phase1_outputs/data/validation_insights.csv"
validation_df.to_csv(validation_insight_path, index=False)
print(f"\nDetailed validation insights saved to {validation_insight_path}")