#!/usr/bin/env python3
"""
Debug Excel Data Matching
Check why Excel data isn't loading for birds 003-199
"""

import pandas as pd
import json
import os

# Configuration
DATASET_PATH = r"D:\vinuu\Biids\bird_dataset"
EXCEL_FILE = "my_bird_info.xlsx"

def debug_excel_data():
    """Debug the Excel file to see what data we actually have."""
    
    print("🔍 DEBUGGING EXCEL DATA MATCHING")
    print("=" * 60)
    
    if not os.path.exists(EXCEL_FILE):
        print(f"❌ Excel file not found: {EXCEL_FILE}")
        return None
    
    try:
        # Read Excel file
        df = pd.read_excel(EXCEL_FILE)
        df = df.fillna('')
        
        print(f"✅ Excel file loaded: {len(df)} rows")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Check each row and what number it should map to
        print(f"\n📊 EXCEL DATA ANALYSIS:")
        print("-" * 40)
        
        lookup_success = 0
        lookup_failed = 0
        
        for index, row in df.iterrows():
            folder_name = str(row.get('Folder_Name', '')).strip()
            common_name = str(row.get('Common_Name', '')).strip()
            
            if folder_name and folder_name.lower() != 'nan':
                if '.' in folder_name:
                    number = folder_name.split('.')[0]
                    lookup_success += 1
                    
                    # Show first 10, then sample of others, then last 10
                    if index < 10 or index % 20 == 0 or index >= len(df) - 10:
                        print(f"  ✅ Row {index+1}: {number} -> {folder_name} -> {common_name}")
                else:
                    lookup_failed += 1
                    print(f"  ❌ Row {index+1}: No dot in folder name: '{folder_name}'")
            else:
                lookup_failed += 1
                print(f"  ❌ Row {index+1}: Empty folder name")
        
        print(f"\n📊 LOOKUP SUMMARY:")
        print(f"✅ Successful lookups: {lookup_success}")
        print(f"❌ Failed lookups: {lookup_failed}")
        
        return df
        
    except Exception as e:
        print(f"❌ Error reading Excel: {e}")
        return None

def create_and_test_lookup(df):
    """Create lookup and test it thoroughly."""
    
    print(f"\n🔍 TESTING LOOKUP CREATION")
    print("-" * 40)
    
    if df is None:
        return {}
    
    lookup = {}
    
    for index, row in df.iterrows():
        folder_name = str(row.get('Folder_Name', '')).strip()
        
        if folder_name and folder_name.lower() != 'nan':
            if '.' in folder_name:
                number = folder_name.split('.')[0]
                lookup[number] = {
                    'folder_name': folder_name,
                    'common_name': str(row.get('Common_Name', '')).strip(),
                    'scientific_name': str(row.get('Scientific_Name', '')).strip(),
                    'description': str(row.get('Description', '')).strip(),
                    'habitat': str(row.get('Habitat', '')).strip(),
                    'sound_description': str(row.get('Sound_Description', '')).strip(),
                    'excel_row': index + 2
                }
    
    print(f"📖 Created lookup for {len(lookup)} birds")
    
    # Test specific numbers
    test_numbers = ['001', '002', '003', '010', '050', '100', '150', '199', '200']
    
    print(f"\n🧪 TESTING SPECIFIC NUMBERS:")
    for number in test_numbers:
        if number in lookup:
            data = lookup[number]
            print(f"  ✅ {number}: {data['common_name']} | {data['description'][:50]}...")
        else:
            print(f"  ❌ {number}: NOT FOUND in lookup")
    
    return lookup

def check_json_files():
    """Check what's actually in the JSON files."""
    
    print(f"\n🔍 CHECKING CREATED JSON FILES")
    print("-" * 40)
    
    test_numbers = ['001', '002', '003', '010', '050', '100', '150', '199', '200']
    
    for number in test_numbers:
        # Find the folder for this number
        folder_found = None
        for item in os.listdir(DATASET_PATH):
            if item.startswith(f"{number}."):
                folder_found = item
                break
        
        if folder_found:
            json_path = os.path.join(DATASET_PATH, folder_found, f"{folder_found}_info.json")
            
            if os.path.exists(json_path):
                try:
                    with open(json_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    common_name = data['basic_info']['common_name']
                    description = data['physical_characteristics']['description']
                    has_excel_data = data['dataset_info']['has_excel_data']
                    
                    if has_excel_data:
                        status = "✅ Excel data"
                    else:
                        status = "🔢 Default data"
                    
                    print(f"  {status} | {number}: {common_name}")
                    print(f"    Description: {description[:80]}...")
                    
                except Exception as e:
                    print(f"  ❌ {number}: Error reading JSON - {e}")
            else:
                print(f"  ❌ {number}: JSON file not found")
        else:
            print(f"  ❌ {number}: Folder not found")

def fix_data_loading():
    """Fix the data loading by recreating JSON files with proper Excel data."""
    
    print(f"\n🔧 FIXING DATA LOADING")
    print("-" * 40)
    
    # Load Excel and create lookup
    df = pd.read_excel(EXCEL_FILE)
    df = df.fillna('')
    
    # Create better lookup - using row index instead of parsing folder names
    print("📖 Creating row-based lookup...")
    
    updated_count = 0
    
    for index, row in df.iterrows():
        # Calculate bird number from row index (1-based)
        bird_number = f"{index + 1:03d}"  # 001, 002, 003, etc.
        
        # Get data from Excel row
        folder_name = str(row.get('Folder_Name', '')).strip()
        common_name = str(row.get('Common_Name', '')).strip()
        scientific_name = str(row.get('Scientific_Name', '')).strip()
        description = str(row.get('Description', '')).strip()
        habitat = str(row.get('Habitat', '')).strip()
        sound_description = str(row.get('Sound_Description', '')).strip()
        
        # Find the actual folder for this bird number
        actual_folder = None
        for item in os.listdir(DATASET_PATH):
            if item.startswith(f"{bird_number}."):
                actual_folder = item
                break
        
        if actual_folder and common_name:  # Only update if we have real data
            json_path = os.path.join(DATASET_PATH, actual_folder, f"{actual_folder}_info.json")
            
            # Load existing JSON
            if os.path.exists(json_path):
                with open(json_path, 'r', encoding='utf-8') as f:
                    json_data = json.load(f)
                
                # Update with Excel data
                json_data['basic_info']['common_name'] = common_name
                json_data['basic_info']['scientific_name'] = scientific_name
                json_data['physical_characteristics']['description'] = description if description else f"Add description for {common_name}"
                json_data['habitat']['primary_habitat'] = habitat
                json_data['sounds']['song_description'] = sound_description
                json_data['dataset_info']['has_excel_data'] = True
                json_data['dataset_info']['excel_row'] = index + 2
                json_data['dataset_info']['last_updated'] = pd.Timestamp.now().isoformat()
                
                # Save updated JSON
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, ensure_ascii=False)
                
                updated_count += 1
                print(f"  ✅ Updated {bird_number}: {common_name}")
    
    print(f"\n📊 Updated {updated_count} JSON files with Excel data")

def main():
    """Main debugging function."""
    
    choice = input("""
🔍 EXCEL DATA DEBUGGING MENU:

1. Debug Excel file (see what data is there)
2. Test lookup creation (see what lookup is created)
3. Check JSON files (see what's in the created files)
4. Fix data loading (update all JSON files with correct Excel data)
5. Do full analysis (1+2+3)
6. Fix everything (4 then 3)
7. Exit

Your choice (1-7): """).strip()
    
    if choice == '1':
        debug_excel_data()
    elif choice == '2':
        df = debug_excel_data()
        create_and_test_lookup(df)
    elif choice == '3':
        check_json_files()
    elif choice == '4':
        fix_data_loading()
    elif choice == '5':
        df = debug_excel_data()
        create_and_test_lookup(df)
        check_json_files()
    elif choice == '6':
        fix_data_loading()
        check_json_files()
    elif choice == '7':
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()