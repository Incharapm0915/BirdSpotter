#!/usr/bin/env python3
"""
Correct Bird Information Matching
Properly matches Excel bird data to the correct numbered folders
"""

import pandas as pd
import json
import os
from datetime import datetime

DATASET_PATH = r"D:\vinuu\Biids\bird_dataset"
EXCEL_FILE = "my_bird_info.xlsx"

def analyze_excel_bird_mapping():
    """Analyze how Excel birds should map to folders."""
    
    print("🔍 ANALYZING EXCEL TO FOLDER MAPPING")
    print("=" * 60)
    
    if not os.path.exists(EXCEL_FILE):
        print(f"❌ Excel file not found: {EXCEL_FILE}")
        return None, None
    
    # Load Excel
    df = pd.read_excel(EXCEL_FILE)
    df = df.fillna('')
    
    print(f"✅ Excel loaded: {len(df)} rows")
    
    # Create proper mapping from Excel
    excel_mapping = {}
    
    print(f"\n📊 EXCEL BIRD MAPPING:")
    print("-" * 40)
    
    for index, row in df.iterrows():
        folder_name = str(row.get('Folder_Name', '')).strip()
        common_name = str(row.get('Common_Name', '')).strip()
        
        if folder_name and '.' in folder_name:
            # Extract bird number from folder name
            bird_number = folder_name.split('.')[0]
            
            excel_mapping[bird_number] = {
                'folder_name': folder_name,
                'common_name': common_name,
                'scientific_name': str(row.get('Scientific_Name', '')).strip(),
                'description': str(row.get('Description', '')).strip(),
                'habitat': str(row.get('Habitat', '')).strip(),
                'sound_description': str(row.get('Sound_Description', '')).strip(),
                'excel_row': index + 2
            }
            
            # Show mapping for verification
            if index < 10 or index % 20 == 0 or index >= len(df) - 10:
                print(f"  Excel Row {index+1}: {bird_number} -> {common_name}")
    
    print(f"\n📖 Created mapping for {len(excel_mapping)} birds")
    
    # Get existing folders
    existing_folders = {}
    if os.path.exists(DATASET_PATH):
        for item in os.listdir(DATASET_PATH):
            if os.path.isdir(os.path.join(DATASET_PATH, item)) and '.' in item:
                number = item.split('.')[0]
                existing_folders[number] = item
    
    print(f"📁 Found {len(existing_folders)} existing folders")
    
    return excel_mapping, existing_folders

def show_mapping_problems(excel_mapping, existing_folders):
    """Show what birds have mapping problems."""
    
    print(f"\n🔍 MAPPING ANALYSIS:")
    print("-" * 30)
    
    excel_has_data = set(excel_mapping.keys())
    folders_exist = set(existing_folders.keys())
    
    # Birds that have Excel data AND existing folders
    perfect_match = excel_has_data & folders_exist
    
    # Birds with Excel data but no folder
    excel_no_folder = excel_has_data - folders_exist
    
    # Birds with folders but no Excel data
    folder_no_excel = folders_exist - excel_has_data
    
    print(f"✅ Perfect matches (Excel + Folder): {len(perfect_match)}")
    print(f"📊 Excel data but no folder: {len(excel_no_folder)}")
    print(f"📁 Folder but no Excel data: {len(folder_no_excel)}")
    
    if excel_no_folder:
        print(f"\n❌ Birds with Excel data but missing folders:")
        for number in sorted(excel_no_folder):
            if number in excel_mapping:
                print(f"  {number}: {excel_mapping[number]['common_name']}")
    
    if folder_no_excel:
        print(f"\n⚠️  Birds with folders but no Excel data:")
        for number in sorted(folder_no_excel)[:10]:  # Show first 10
            if number in existing_folders:
                print(f"  {number}: {existing_folders[number]}")
        if len(folder_no_excel) > 10:
            print(f"  ... and {len(folder_no_excel) - 10} more")
    
    return perfect_match, excel_no_folder, folder_no_excel

def correct_all_bird_data(excel_mapping, existing_folders):
    """Correctly match and update all bird data."""
    
    print(f"\n🔧 CORRECTING ALL BIRD DATA")
    print("-" * 40)
    
    updated_count = 0
    error_count = 0
    no_data_count = 0
    
    # Process all existing folders
    for number in sorted(existing_folders.keys()):
        folder_name = existing_folders[number]
        json_path = os.path.join(DATASET_PATH, folder_name, f"{folder_name}_info.json")
        
        # Check if we have Excel data for this bird
        if number in excel_mapping:
            excel_data = excel_mapping[number]
            
            try:
                # Load existing JSON
                if os.path.exists(json_path):
                    with open(json_path, 'r', encoding='utf-8') as f:
                        json_data = json.load(f)
                else:
                    # Create basic structure if JSON doesn't exist
                    json_data = {
                        "basic_info": {},
                        "physical_characteristics": {},
                        "habitat": {},
                        "sounds": {},
                        "dataset_info": {}
                    }
                
                # Update with CORRECT Excel data
                json_data['basic_info']['common_name'] = excel_data['common_name']
                json_data['basic_info']['scientific_name'] = excel_data['scientific_name']
                json_data['basic_info']['species_code'] = number
                
                # Update description
                description = excel_data['description']
                if description and description.lower() != 'nan':
                    json_data['physical_characteristics']['description'] = description
                else:
                    json_data['physical_characteristics']['description'] = f"Physical description for {excel_data['common_name']}"
                
                # Update habitat
                habitat = excel_data['habitat']
                if habitat and habitat.lower() != 'nan':
                    json_data['habitat']['primary_habitat'] = habitat
                else:
                    json_data['habitat']['primary_habitat'] = ""
                
                # Update sound description
                sound_desc = excel_data['sound_description']
                if sound_desc and sound_desc.lower() != 'nan':
                    json_data['sounds']['song_description'] = sound_desc
                else:
                    json_data['sounds']['song_description'] = ""
                
                # Mark as correctly matched
                json_data['dataset_info']['has_excel_data'] = True
                json_data['dataset_info']['excel_row'] = excel_data['excel_row']
                json_data['dataset_info']['folder_name'] = folder_name
                json_data['dataset_info']['species_number'] = number
                json_data['dataset_info']['correctly_matched'] = True
                json_data['dataset_info']['last_updated'] = datetime.now().isoformat()
                
                # Save corrected JSON
                with open(json_path, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, ensure_ascii=False)
                
                updated_count += 1
                print(f"✅ {number}: {folder_name} -> {excel_data['common_name']}")
                
            except Exception as e:
                error_count += 1
                print(f"❌ {number}: Error updating {folder_name} - {e}")
        
        else:
            # No Excel data for this bird - leave with default/existing data
            no_data_count += 1
            
            # Still mark the JSON as processed
            try:
                if os.path.exists(json_path):
                    with open(json_path, 'r', encoding='utf-8') as f:
                        json_data = json.load(f)
                    
                    json_data['dataset_info']['has_excel_data'] = False
                    json_data['dataset_info']['correctly_matched'] = True
                    json_data['dataset_info']['last_updated'] = datetime.now().isoformat()
                    
                    with open(json_path, 'w', encoding='utf-8') as f:
                        json.dump(json_data, f, indent=2, ensure_ascii=False)
                
                print(f"○ {number}: {folder_name} -> No Excel data")
                
            except Exception as e:
                print(f"❌ {number}: Error processing {folder_name} - {e}")
    
    print(f"\n📊 CORRECTION SUMMARY:")
    print(f"✅ Updated with Excel data: {updated_count}")
    print(f"○ No Excel data available: {no_data_count}")
    print(f"❌ Errors: {error_count}")
    print(f"📊 Total processed: {updated_count + no_data_count}")

def verify_correct_matching():
    """Verify that birds now have the correct information."""
    
    print(f"\n🔍 VERIFYING CORRECT MATCHING")
    print("-" * 40)
    
    # Test specific birds to make sure they have correct info
    test_cases = [
        ('001', 'Black-footed Albatross'),
        ('002', 'Laysan Albatross'),
        ('003', 'Sooty Albatross'),
        ('017', 'Cardinal'),
        ('073', 'Blue Jay'),
        ('047', 'American Goldfinch'),
        ('200', 'Common Yellowthroat')
    ]
    
    correct_matches = 0
    
    for number, expected_name in test_cases:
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
                    
                    actual_name = data['basic_info']['common_name']
                    has_excel_data = data['dataset_info'].get('has_excel_data', False)
                    
                    if expected_name.lower() in actual_name.lower():
                        status = "✅ CORRECT"
                        correct_matches += 1
                    else:
                        status = "❌ WRONG"
                    
                    excel_status = "📊" if has_excel_data else "○"
                    
                    print(f"{status} {excel_status} | {number}: Expected '{expected_name}' -> Got '{actual_name}'")
                    
                except Exception as e:
                    print(f"❌ {number}: Error reading - {e}")
        else:
            print(f"❌ {number}: Folder not found")
    
    print(f"\n📊 VERIFICATION RESULTS:")
    print(f"✅ Correct matches: {correct_matches}/{len(test_cases)}")
    
    if correct_matches == len(test_cases):
        print(f"🎉 PERFECT! All test birds have correct information!")
    else:
        print(f"⚠️  Some birds still have incorrect information")

def main():
    """Main function."""
    
    choice = input("""
🔧 CORRECT BIRD MATCHING OPTIONS:

1. Analyze Excel to folder mapping
2. Correct all bird data (fix the wrong matching)
3. Verify correct matching (test specific birds)
4. Full correction process (1+2+3) - RECOMMENDED
5. Exit

Your choice (1-5): """).strip()
    
    if choice == '1':
        excel_mapping, existing_folders = analyze_excel_bird_mapping()
        if excel_mapping and existing_folders:
            show_mapping_problems(excel_mapping, existing_folders)
    
    elif choice == '2':
        excel_mapping, existing_folders = analyze_excel_bird_mapping()
        if excel_mapping and existing_folders:
            correct_all_bird_data(excel_mapping, existing_folders)
    
    elif choice == '3':
        verify_correct_matching()
    
    elif choice == '4':
        excel_mapping, existing_folders = analyze_excel_bird_mapping()
        if excel_mapping and existing_folders:
            show_mapping_problems(excel_mapping, existing_folders)
            correct_all_bird_data(excel_mapping, existing_folders)
            verify_correct_matching()
    
    elif choice == '5':
        print("👋 Goodbye!")
    
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()