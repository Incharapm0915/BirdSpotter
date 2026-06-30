#!/usr/bin/env python3
"""
Excel to Bird Info JSON Converter
Specifically designed for your my_bird_info.xlsx file structure
Creates individual JSON files in numbered bird folders
"""

import pandas as pd
import json
import os
from datetime import datetime
from pathlib import Path

# Configuration
DATASET_PATH = r"D:\vinuu\Biids\bird_dataset"
EXCEL_FILE = "my_bird_info.xlsx"

def ensure_folder_structure():
    """Ensure the main dataset folder exists."""
    if not os.path.exists(DATASET_PATH):
        os.makedirs(DATASET_PATH)
        print(f"Created dataset directory: {DATASET_PATH}")

def process_excel_to_json():
    """Process your Excel file and create JSON files in numbered folders."""
    
    print("Processing your bird information Excel file...")
    print("=" * 60)
    
    # Check if Excel file exists
    if not os.path.exists(EXCEL_FILE):
        print(f"Excel file not found: {EXCEL_FILE}")
        print("Please make sure my_bird_info.xlsx is in the same folder as this script.")
        return
    
    # Ensure dataset folder exists
    ensure_folder_structure()
    
    try:
        # Read the Excel file
        df = pd.read_excel(EXCEL_FILE)
        print(f"✓ Excel file loaded: {len(df)} rows found")
        
        # Display column information
        print(f"✓ Columns found: {list(df.columns)}")
        
        # Replace NaN values with empty strings
        df = df.fillna('')
        
        created_count = 0
        updated_count = 0
        error_count = 0
        
        print(f"\nProcessing bird information...")
        print("-" * 40)
        
        for index, row in df.iterrows():
            try:
                # Extract folder name
                folder_name = str(row['Folder_Name']).strip()
                
                if not folder_name or folder_name.lower() == 'nan':
                    print(f"Skipping row {index + 1}: No folder name")
                    continue
                
                # Extract information from Excel row
                common_name = str(row['Common_Name']).strip()
                scientific_name = str(row['Scientific_Name']).strip()
                description = str(row['Description']).strip()
                habitat = str(row['Habitat']).strip()
                sound_description = str(row['Sound_Description']).strip()
                
                # Create folder path
                folder_path = os.path.join(DATASET_PATH, folder_name)
                
                # Create folder structure if it doesn't exist
                os.makedirs(folder_path, exist_ok=True)
                os.makedirs(os.path.join(folder_path, 'images'), exist_ok=True)
                os.makedirs(os.path.join(folder_path, 'sounds'), exist_ok=True)
                
                # Extract species number from folder name
                species_number = folder_name.split('.')[0] if '.' in folder_name else str(index + 1).zfill(3)
                
                # Create comprehensive JSON structure
                json_data = {
                    "basic_info": {
                        "common_name": common_name,
                        "scientific_name": scientific_name,
                        "family": "",
                        "order": "",
                        "species_code": species_number,
                        "alternate_names": []
                    },
                    "physical_characteristics": {
                        "size": {
                            "length": "",
                            "wingspan": "",
                            "weight": ""
                        },
                        "description": description if description and description.lower() != 'nan' else f"Physical description for {common_name}",
                        "male_features": "",
                        "female_features": "",
                        "distinctive_marks": []
                    },
                    "behavior": {
                        "feeding_behavior": "",
                        "nesting_behavior": "",
                        "migration_pattern": "",
                        "social_behavior": "",
                        "activity_pattern": "Diurnal"
                    },
                    "habitat": {
                        "primary_habitat": habitat if habitat and habitat.lower() != 'nan' else "",
                        "nesting_sites": "",
                        "elevation_range": "",
                        "habitat_preferences": []
                    },
                    "diet": {
                        "primary_diet": "",
                        "food_sources": [],
                        "seasonal_diet": {
                            "spring_summer": "",
                            "fall_winter": ""
                        }
                    },
                    "sounds": {
                        "song_description": sound_description if sound_description and sound_description.lower() != 'nan' else "",
                        "call_description": "",
                        "alarm_call": "",
                        "sound_patterns": {
                            "dawn_song": "",
                            "contact_calls": "",
                            "alarm_calls": ""
                        }
                    },
                    "distribution": {
                        "range": "",
                        "breeding_range": "",
                        "winter_range": "",
                        "year_round_range": ""
                    },
                    "conservation": {
                        "status": "",
                        "population_trend": "",
                        "threats": [],
                        "conservation_efforts": ""
                    },
                    "interesting_facts": [],
                    "identification_tips": {
                        "key_features": [],
                        "similar_species": [],
                        "best_identification_methods": []
                    },
                    "seasonal_information": {
                        "spring": "",
                        "summer": "",
                        "fall": "",
                        "winter": ""
                    },
                    "dataset_info": {
                        "folder_name": folder_name,
                        "species_number": species_number,
                        "excel_row": index + 2,  # +2 because Excel is 1-indexed and has header
                        "image_folder": os.path.join(folder_path, 'images'),
                        "sound_folder": os.path.join(folder_path, 'sounds'),
                        "created_from_excel": True,
                        "created_date": datetime.now().isoformat(),
                        "last_updated": datetime.now().isoformat()
                    }
                }
                
                # Create JSON file path
                json_file_path = os.path.join(folder_path, f"{folder_name}_info.json")
                
                # Check if file already exists
                file_exists = os.path.exists(json_file_path)
                
                # Save JSON file
                with open(json_file_path, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, ensure_ascii=False)
                
                if file_exists:
                    updated_count += 1
                    print(f"✓ Updated: {folder_name}")
                else:
                    created_count += 1
                    print(f"✓ Created: {folder_name}")
                
            except Exception as e:
                error_count += 1
                print(f"✗ Error processing row {index + 1} ({folder_name}): {e}")
        
        # Summary
        print("\n" + "=" * 60)
        print("PROCESSING SUMMARY")
        print("=" * 60)
        print(f"Total rows processed: {len(df)}")
        print(f"JSON files created: {created_count}")
        print(f"JSON files updated: {updated_count}")
        print(f"Errors encountered: {error_count}")
        print(f"Success rate: {((created_count + updated_count) / len(df) * 100):.1f}%")
        
        if created_count + updated_count > 0:
            print(f"\n✓ Successfully processed {created_count + updated_count} bird species!")
            print(f"✓ JSON files are now ready for model training")
            print(f"✓ Each bird folder now contains:")
            print(f"  - images/ folder (for your bird images)")
            print(f"  - sounds/ folder (for your bird audio files)")
            print(f"  - {folder_name}_info.json (bird information)")
        
        return True
        
    except Exception as e:
        print(f"Error reading Excel file: {e}")
        return False

def verify_json_files():
    """Verify that JSON files were created correctly."""
    
    print("\nVerifying created JSON files...")
    print("-" * 40)
    
    if not os.path.exists(DATASET_PATH):
        print(f"Dataset path not found: {DATASET_PATH}")
        return
    
    folders_with_json = 0
    folders_without_json = 0
    sample_files = []
    
    for item in os.listdir(DATASET_PATH):
        item_path = os.path.join(DATASET_PATH, item)
        if os.path.isdir(item_path):
            json_file = os.path.join(item_path, f"{item}_info.json")
            if os.path.exists(json_file):
                folders_with_json += 1
                if len(sample_files) < 5:  # Keep first 5 for sampling
                    sample_files.append((item, json_file))
            else:
                folders_without_json += 1
                print(f"Missing JSON: {item}")
    
    print(f"✓ Folders with JSON files: {folders_with_json}")
    print(f"○ Folders without JSON files: {folders_without_json}")
    
    # Show sample of created files
    if sample_files:
        print(f"\nSample of created files:")
        for folder_name, json_path in sample_files:
            try:
                with open(json_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"✓ {folder_name}: {data['basic_info']['common_name']}")
            except Exception as e:
                print(f"✗ {folder_name}: Error reading JSON - {e}")

def show_folder_structure_sample():
    """Show what the folder structure looks like after processing."""
    
    print("\nExpected folder structure after processing:")
    print("-" * 50)
    print("D:\\vinuu\\Biids\\bird_dataset\\")
    print("├── 001.Black_footed_Albatross\\")
    print("│   ├── images\\")
    print("│   ├── sounds\\")
    print("│   └── 001.Black_footed_Albatross_info.json")
    print("├── 002.Laysan_Albatross\\")
    print("│   ├── images\\")
    print("│   ├── sounds\\")
    print("│   └── 002.Laysan_Albatross_info.json")
    print("├── 003.Sooty_Albatross\\")
    print("│   ├── images\\")
    print("│   ├── sounds\\")
    print("│   └── 003.Sooty_Albatross_info.json")
    print("└── ... (197 more bird folders)")

def main():
    """Main function."""
    
    print("Bird Information JSON Creator")
    print("For my_bird_info.xlsx file")
    print("=" * 40)
    
    if not os.path.exists(EXCEL_FILE):
        print(f"Excel file '{EXCEL_FILE}' not found in current directory.")
        print("Please make sure the file is in the same folder as this script.")
        return
    
    print(f"✓ Found Excel file: {EXCEL_FILE}")
    
    choice = input("""
Choose an option:
1. Process Excel file and create JSON files
2. Verify existing JSON files
3. Show expected folder structure
4. Process Excel + Verify + Show structure (recommended)
5. Exit

Your choice (1-5): """).strip()
    
    if choice == '1':
        process_excel_to_json()
    elif choice == '2':
        verify_json_files()
    elif choice == '3':
        show_folder_structure_sample()
    elif choice == '4':
        if process_excel_to_json():
            verify_json_files()
            show_folder_structure_sample()
    elif choice == '5':
        print("Goodbye!")
    else:
        print("Invalid choice. Please run again and choose 1-5.")

if __name__ == "__main__":
    main()