#!/usr/bin/env python3
"""
Fix Common Name and Scientific Name in JSON Files
Specifically targets the common_name and scientific_name fields
"""

import pandas as pd
import json
import os
from datetime import datetime

DATASET_PATH = r"D:\vinuu\Biids\bird_dataset"
EXCEL_FILE = "my_bird_info.xlsx"

def debug_excel_names():
    """Debug what names are actually in the Excel file."""
    
    print("🔍 DEBUGGING EXCEL NAMES")
    print("=" * 50)
    
    if not os.path.exists(EXCEL_FILE):
        print(f"❌ Excel file not found: {EXCEL_FILE}")
        return None
    
    try:
        df = pd.read_excel(EXCEL_FILE)
        df = df.fillna('')
        
        print(f"✅ Excel loaded: {len(df)} rows")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Check specific name columns
        print(f"\n📊 SAMPLE NAMES FROM EXCEL:")
        print("-" * 40)
        
        for index in [0, 1, 2, 10, 50, 100, 150, 199]:  # Sample rows
            if index < len(df):
                row = df.iloc[index]
                folder_name = str(row.get('Folder_Name', '')).strip()
                common_name = str(row.get('Common_Name', '')).strip()
                scientific_name = str(row.get('Scientific_Name', '')).strip()
                
                print(f"Row {index+1}: {folder_name}")
                print(f"  Common: '{common_name}' (length: {len(common_name)})")
                print(f"  Scientific: '{scientific_name}' (length: {len(scientific_name)})")
                print()
        
        return df
        
    except Exception as e:
        print(f"❌ Error reading Excel: {e}")
        return None

def check_current_json_names():
    """Check what names are currently in the JSON files."""
    
    print(f"🔍 CHECKING CURRENT JSON NAMES")
    print("-" * 40)
    
    test_numbers = ['001', '002', '003', '050', '100', '150', '200']
    
    for number in test_numbers:
        # Find folder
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
                    
                    current_common = data.get('basic_info', {}).get('common_name', 'NOT_FOUND')
                    current_scientific = data.get('basic_info', {}).get('scientific_name', 'NOT_FOUND')
                    
                    print(f"{number}: {folder_found}")
                    print(f"  JSON Common: '{current_common}'")
                    print(f"  JSON Scientific: '{current_scientific}'")
                    print()
                    
                except Exception as e:
                    print(f"❌ {number}: Error reading JSON - {e}")
            else:
                print(f"❌ {number}: JSON file not found")

def fix_names_in_all_json():
    """Specifically fix the common_name and scientific_name fields."""
    
    print(f"🔧 FIXING NAMES IN ALL JSON FILES")
    print("-" * 50)
    
    # Load Excel data
    df = pd.read_excel(EXCEL_FILE)
    df = df.fillna('')
    
    # Create mapping from folder name to data
    name_mapping = {}
    
    for index, row in df.iterrows():
        folder_name = str(row.get('Folder_Name', '')).strip()
        common_name = str(row.get('Common_Name', '')).strip()
        scientific_name = str(row.get('Scientific_Name', '')).strip()
        
        if folder_name and '.' in folder_name:
            number = folder_name.split('.')[0]
            
            # Clean up the names
            if common_name and common_name.lower() not in ['nan', 'none', '']:
                clean_common = common_name.strip()
            else:
                clean_common = ""
            
            if scientific_name and scientific_name.lower() not in ['nan', 'none', '']:
                clean_scientific = scientific_name.strip()
            else:
                clean_scientific = ""
            
            name_mapping[number] = {
                'common_name': clean_common,
                'scientific_name': clean_scientific,
                'folder_name': folder_name
            }
    
    print(f"📖 Created name mapping for {len(name_mapping)} birds")
    
    # Update JSON files
    updated_count = 0
    error_count = 0
    
    print(f"\n📝 Updating JSON files...")
    print("-" * 30)
    
    for number, data in sorted(name_mapping.items()):
        # Find the actual folder
        folder_found = None
        for item in os.listdir(DATASET_PATH):
            if item.startswith(f"{number}."):
                folder_found = item
                break
        
        if not folder_found:
            print(f"❌ {number}: Folder not found")
            error_count += 1
            continue
        
        json_path = os.path.join(DATASET_PATH, folder_found, f"{folder_found}_info.json")
        
        if not os.path.exists(json_path):
            print(f"❌ {number}: JSON file not found")
            error_count += 1
            continue
        
        try:
            # Load existing JSON
            with open(json_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            
            # Ensure basic_info structure exists
            if 'basic_info' not in json_data:
                json_data['basic_info'] = {}
            
            # Update names - FORCE the values
            json_data['basic_info']['common_name'] = data['common_name']
            json_data['basic_info']['scientific_name'] = data['scientific_name']
            
            # Also update the timestamp
            if 'dataset_info' not in json_data:
                json_data['dataset_info'] = {}
            
            json_data['dataset_info']['names_updated'] = datetime.now().isoformat()
            json_data['dataset_info']['has_correct_names'] = True
            
            # Save the updated JSON - FORCE write
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
            
            updated_count += 1
            
            # Show progress
            common_display = data['common_name'][:30] if data['common_name'] else "NO_NAME"
            scientific_display = data['scientific_name'][:30] if data['scientific_name'] else "NO_SCIENTIFIC"
            
            print(f"✅ {number}: {common_display} | {scientific_display}")
            
        except Exception as e:
            error_count += 1
            print(f"❌ {number}: Error - {e}")
    
    print(f"\n📊 NAMES UPDATE SUMMARY:")
    print(f"✅ Updated: {updated_count}")
    print(f"❌ Errors: {error_count}")
    
    return updated_count

def verify_names_fix():
    """Verify that names are now correctly loaded."""
    
    print(f"\n🔍 VERIFYING NAMES FIX")
    print("-" * 40)
    
    test_numbers = ['001', '002', '003','007', '050', '073', '100', '150', '200']
    
    correct_count = 0
    empty_count = 0
    
    for number in test_numbers:
        # Find folder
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
                    
                    common_name = data.get('basic_info', {}).get('common_name', '')
                    scientific_name = data.get('basic_info', {}).get('scientific_name', '')
                    
                    if common_name and common_name.strip():
                        status = "✅ HAS COMMON"
                        correct_count += 1
                    else:
                        status = "❌ NO COMMON"
                        empty_count += 1
                    
                    if scientific_name and scientific_name.strip():
                        sci_status = "✅ HAS SCIENTIFIC"
                    else:
                        sci_status = "❌ NO SCIENTIFIC"
                    
                    print(f"{status} {sci_status} | {number}: '{common_name}' | '{scientific_name}'")
                    
                except Exception as e:
                    print(f"❌ {number}: Error reading - {e}")
                    empty_count += 1
    
    print(f"\n📊 VERIFICATION RESULTS:")
    print(f"✅ Birds with names: {correct_count}")
    print(f"❌ Birds missing names: {empty_count}")
    
    if correct_count >= len(test_numbers) - 1:  # Allow for 1 error
        print(f"🎉 SUCCESS! Names are now loaded correctly!")
    else:
        print(f"⚠️  Still have issues with names")

def show_sample_complete_json():
    """Show a complete JSON structure for verification."""
    
    print(f"\n📄 SAMPLE COMPLETE JSON STRUCTURE:")
    print("-" * 40)
    
    # Show bird 001 as example
    folder_found = None
    for item in os.listdir(DATASET_PATH):
        if item.startswith("001."):
            folder_found = item
            break
    
    if folder_found:
        json_path = os.path.join(DATASET_PATH, folder_found, f"{folder_found}_info.json")
        
        if os.path.exists(json_path):
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Show just the basic_info section
                basic_info = data.get('basic_info', {})
                
                print("basic_info section:")
                print(json.dumps(basic_info, indent=2, ensure_ascii=False))
                
            except Exception as e:
                print(f"Error reading sample: {e}")

def main():
    """Main function."""
    
    choice = input("""
🔧 FIX NAMES IN JSON FILES:

1. Debug Excel names (see what's in Excel)
2. Check current JSON names (see what's in JSON files now)
3. Fix names in all JSON files (FORCE update names)
4. Verify names fix (check that it worked)
5. Show sample JSON structure
6. Complete fix process (1+2+3+4) - RECOMMENDED
7. Exit

Your choice (1-7): """).strip()
    
    if choice == '1':
        debug_excel_names()
    elif choice == '2':
        check_current_json_names()
    elif choice == '3':
        fix_names_in_all_json()
    elif choice == '4':
        verify_names_fix()
    elif choice == '5':
        show_sample_complete_json()
    elif choice == '6':
        debug_excel_names()
        check_current_json_names()
        fix_names_in_all_json()
        verify_names_fix()
    elif choice == '7':
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()