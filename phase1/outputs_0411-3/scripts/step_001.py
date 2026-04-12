import pandas as pd
import os
import re
from pathlib import Path

def extract_columns_from_schema(schema_path):
    """Extract column names from a schema file."""
    with open(schema_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Look for variable mappings in markdown-style tables
    columns = set()
    
    # Pattern to match variable name, label, and description in tables
    # Looking for patterns like "| **VARIABLE_NAME** | Label | Description |"
    var_pattern = r'\|\s*\*\*(\w+)\*\*\s*\||\|\s*(\w+)\s*\|'  # Match bold or regular variable names
    
    # Also look for simple variable listings
    simple_var_pattern = r'(?:^|\n)(\w+):\s'  # Variables followed by colon
    
    matches = re.findall(var_pattern, content)
    for match in matches:
        # Each match is a tuple, take the non-empty element
        var = [m for m in match if m][0] if match else None
        if var:
            columns.add(var)
    
    # Add simple pattern matches
    simple_matches = re.findall(simple_var_pattern, content)
    columns.update(simple_matches)
    
    # Special handling for range notation like CCSR1X-3X
    expanded_columns = set()
    for col in columns:
        # Handle range notation like CCSR1X-3X -> CCSR1X, CCSR2X, CCSR3X
        range_match = re.match(r'([A-Z]+)(\d+)[X]?-(\d+)[X]?', col)
        if range_match:
            prefix, start, end = range_match.groups()
            start_num, end_num = int(start), int(end)
            for i in range(start_num, end_num + 1):
                expanded_columns.add(f"{prefix}{i}X")
        else:
            expanded_columns.add(col)
    
    return sorted(list(expanded_columns))

# Test with one schema file
schema_path = "data/1 Medical Conditions/H207/schema.txt"
columns = extract_columns_from_schema(schema_path)
print("Sample columns extracted from schema:", columns[:10])
print("Total columns:", len(columns))