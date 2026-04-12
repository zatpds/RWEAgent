import pandas as pd
import numpy as np
from pathlib import Path

def analyze_core_study_variables():
    """Analyze the core variables needed for the high cholesterol study."""
    
    # Load the validation results
    validation_df = pd.read_csv("phase1_outputs/data/validation_insights.csv")
    
    # Define core variables needed for the study by category
    core_study_vars = {
        1: ["DUPERSID", "CONDIDX", "CCSR1X", "CCSR2X", "CCSR3X", "ICD10CDX"],  # Medical Conditions
        2: ["CONDIDX", "EVNTIDX", "LINKIDX", "EVENTYPE"],  # Condition-Event Link
        3: ["DUPERSID", "EVNTIDX"],  # Office-Based Visits
        4: ["DUPERSID", "EVNTIDX"],  # Outpatient Visits
        5: ["DUPERSID", "EVNTIDX"],  # Emergency Room Visits
        6: ["DUPERSID", "LINKIDX", "TC1", "TC2", "TC3"],  # Prescribed Medicines
        7: ["DUPERSID", "EVNTIDX"],  # Hospital Inpatient Stays
        8: ["DUPERSID", "EVNTIDX"],  # Home Health
        9: ["DUPERSID", "AGE18X", "AGE19X", "AGE21X", "AGE22X", "SEX", "CHOLDX", "PERWT18F", "PERWT19F", "PERWT21F", "PERWT22F", "VARSTR", "VARPSU"]  # Full-Year Consolidated
    }
    
    # Extract core study variable validation results
    core_validation = []
    for cat_num, vars_list in core_study_vars.items():
        for var in vars_list:
            var_mask = (validation_df['variable'] == var)
            cat_validation = validation_df[var_mask].copy()
            if not cat_validation.empty:
                core_validation.append(cat_validation)
    
    if core_validation:
        core_validation_df = pd.concat(core_validation, ignore_index=True)
    else:
        core_validation_df = pd.DataFrame()  # Empty dataframe if no matches
    
    print("Core Study Variables Validation Results:")
    print("=" * 50)
    
    if not core_validation_df.empty:
        print(f"Total core variable instances: {len(core_validation_df)}")
        print(f"Successfully found variables: {core_validation_df['exists'].sum()}")
        print(f"Missing variables: {(~core_validation_df['exists']).sum()}")
        
        # Show details for missing variables
        missing_vars = core_validation_df[~core_validation_df['exists']]
        if not missing_vars.empty:
            print("\nMissing variables:")
            print(missing_vars[['year', 'category', 'variable']])
        
        # Show summary by category
        print("\nValidation by Category:")
        for cat_num in sorted(core_validation_df['category_num'].unique()):
            cat_data = core_validation_df[core_validation_df['category_num'] == cat_num]
            cat_name = cat_data['category'].iloc[0] if not cat_data.empty else f"Category {cat_num}"
            exists_count = cat_data['exists'].sum()
            total_count = len(cat_data)
            print(f"  {cat_num}. {cat_name}: {exists_count}/{total_count} variables found")
        
        # Detailed analysis of key variables
        print("\nDetailed Analysis of Key Variables:")
        key_vars = ['DUPERSID', 'CHOLDX', 'TC1', 'CCSR1X', 'ICD10CDX', 'PERWT18F', 'PERWT19F', 'PERWT21F', 'PERWT22F']
        for var in key_vars:
            var_data = core_validation_df[core_validation_df['variable'] == var]
            if not var_data.empty:
                exists_pct = (var_data['exists'].sum() / len(var_data)) * 100
                avg_reserved = var_data['n_reserved_codes'].mean()
                print(f"  {var}: {var_data['exists'].sum()}/{len(var_data)} found, "
                      f"{exists_pct:.1f}% present, avg {avg_reserved:.1f} reserved codes")
    
    # Create a summary report for core variables
    summary_data = []
    for cat_num, vars_list in core_study_vars.items():
        for var in vars_list:
            var_data = core_validation_df[core_validation_df['variable'] == var]
            if not var_data.empty:
                exists_pct = (var_data['exists'].sum() / len(var_data)) * 100
                avg_reserved = var_data['n_reserved_codes'].mean() if var_data['n_reserved_codes'].any() else 0
                avg_missing = var_data['pct_missing'].mean()
                
                summary_data.append({
                    'category_num': cat_num,
                    'category': var_data['category'].iloc[0],
                    'variable': var,
                    'found_instances': var_data['exists'].sum(),
                    'total_instances': len(var_data),
                    'presence_rate': exists_pct,
                    'avg_reserved_codes': avg_reserved,
                    'avg_pct_missing': avg_missing
                })
    
    if summary_data:
        core_summary_df = pd.DataFrame(summary_data)
        
        # Save core variables validation summary
        core_summary_path = "phase1_outputs/data/core_variables_validation.csv"
        core_summary_df.to_csv(core_summary_path, index=False)
        print(f"\nCore variables validation summary saved to {core_summary_path}")
        
        # Create a markdown report for core variables
        md_report_path = "phase1_outputs/core_variables_report.md"
        with open(md_report_path, 'w') as f:
            f.write("# Core Variables Validation Report\n\n")
            f.write("This report validates the essential variables needed for the high cholesterol treatment patterns study.\n\n")
            
            f.write("## Summary\n")
            total_found = core_summary_df['found_instances'].sum()
            total_possible = core_summary_df['total_instances'].sum()
            overall_presence = (total_found / total_possible) * 100
            f.write(f"- Total core variable instances: {total_possible}\n")
            f.write(f"- Found: {total_found}\n")
            f.write(f"- Missing: {total_possible - total_found}\n")
            f.write(f"- Overall presence rate: {overall_presence:.2f}%\n\n")
            
            f.write("## By Category\n")
            for cat_num in sorted(core_summary_df['category_num'].unique()):
                cat_data = core_summary_df[core_summary_df['category_num'] == cat_num]
                cat_name = cat_data['category'].iloc[0]
                found = cat_data['found_instances'].sum()
                total = cat_data['total_instances'].sum()
                cat_presence = (found / total) * 100
                f.write(f"- {cat_num}. {cat_name}: {found}/{total} ({cat_presence:.1f}%)\n")
            
            f.write("\n## Detailed Results\n")
            f.write("| Category | Variable | Found/Total | Presence Rate | Avg Reserved Codes | Avg Missing % |\n")
            f.write("|----------|----------|-------------|---------------|-------------------|---------------|\n")
            for _, row in core_summary_df.iterrows():
                f.write(f"| {row['category_num']} | {row['variable']} | {row['found_instances']}/{row['total_instances']} | {row['presence_rate']:.1f}% | {row['avg_reserved_codes']:.1f} | {row['avg_pct_missing']:.1f}% |\n")
        
        print(f"Core variables report saved to {md_report_path}")
        
        print("\nCore Variables Summary Table:")
        print(core_summary_df.to_string(index=False))
    
    return core_validation_df, core_summary_df

# Analyze core study variables
core_validation_df, core_summary_df = analyze_core_study_variables()

# Verify that all critical variables are present
critical_vars = ['DUPERSID', 'CHOLDX', 'TC1', 'CCSR1X', 'ICD10CDX', 'PERWT18F', 'PERWT19F', 'PERWT21F', 'PERWT22F', 'VARSTR', 'VARPSU']

print(f"\nCritical variables verification:")
for var in critical_vars:
    var_check = core_validation_df[core_validation_df['variable'] == var]
    if not var_check.empty and var_check['exists'].all():
        print(f"✓ {var}: All instances present")
    elif not var_check.empty:
        missing_count = (~var_check['exists']).sum()
        print(f"⚠ {var}: {missing_count} instance(s) missing")
    else:
        print(f"✗ {var}: Not found")