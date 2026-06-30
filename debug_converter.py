#!/usr/bin/env python3
"""
Debug Excel Converter - Shows exactly what's happening with each row
"""

import pandas as pd
import json
import os
from datetime import datetime

# Configuration
DATASET_PATH = r"D:\vinuu\Biids\bird_dataset"
EXCEL_FILE = "my_bird_info.xlsx"

def debug_excel_file():
    """Debug the Excel file to see what data we actually have."""
    
    print("DEBUGGING EXCEL FILE")
    print("=" * 50)
    
    if not os.path.exists(EXCEL_FILE):
        print(f"❌ Excel file not found: {EXCEL_FILE}")
        return None
    
    try:
        # Read Excel file
        df = pd.read_excel(EXCEL_FILE)
        print(f"✅ Excel file loaded successfully")
        print(f"📊 Total rows: {len(df)}")
        print(f"📋 Columns: {list(df.columns)}")
        
        # Check for empty rows
        non_empty_rows = df.dropna(how='all')
        print(f"📝 Non-empty rows: {len(non_empty_rows)}")
        
        # Show first few rows
        print(f"\n📄 First 5 rows of data:")
        for i in range(min(5, len(df))):
            row = df.iloc[i]
            folder_name = str(row.get('Folder_Name', 'NO_FOLDER')).strip()
            common_name = str(row.get('Common_Name', 'NO_NAME')).strip()
            print(f"  Row {i+1}: {folder_name} -> {common_name}")
        
        # Show last few rows
        if len(df) > 5:
            print(f"\n📄 Last 5 rows of data:")
            for i in range(max(0, len(df)-5), len(df)):
                row = df.iloc[i]
                folder_name = str(row.get('Folder_Name', 'NO_FOLDER')).strip()
                common_name = str(row.get('Common_Name', 'NO_NAME')).strip()
                print(f"  Row {i+1}: {folder_name} -> {common_name}")
        
        # Check for missing folder names
        missing_folders = 0
        for i, row in df.iterrows():
            folder_name = str(row.get('Folder_Name', '')).strip()
            if not folder_name or folder_name.lower() in ['nan', 'none', '']:
                missing_folders += 1
        
        print(f"\n⚠️  Rows with missing folder names: {missing_folders}")
        
        return df
        
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return None

def debug_existing_folders():
    """Check what bird folders actually exist."""
    
    print(f"\nDEBUGGING EXISTING FOLDERS")
    print("=" * 50)
    
    if not os.path.exists(DATASET_PATH):
        print(f"❌ Dataset path doesn't exist: {DATASET_PATH}")
        print(f"🔧 Creating dataset directory...")
        os.makedirs(DATASET_PATH)
        return []
    
    # Find all numbered folders
    bird_folders = []
    all_items = os.listdir(DATASET_PATH)
    
    for item in all_items:
        item_path = os.path.join(DATASET_PATH, item)
        if os.path.isdir(item_path) and '.' in item:
            bird_folders.append(item)
    
    bird_folders.sort()
    
    print(f"📁 Total folders found: {len(bird_folders)}")
    
    if len(bird_folders) > 0:
        print(f"📁 First 10 folders:")
        for folder in bird_folders[:10]:
            print(f"  - {folder}")
        
        if len(bird_folders) > 10:
            print(f"📁 Last 10 folders:")
            for folder in bird_folders[-10:]:
                print(f"  - {folder}")
    else:
        print(f"❌ No numbered bird folders found!")
        print(f"📂 Contents of {DATASET_PATH}:")
        for item in all_items:
            print(f"  - {item}")
    
    return bird_folders

def debug_processing():
    """Debug the actual processing with detailed output."""
    
    print(f"\nDEBUGGING PROCESSING")
    print("=" * 50)
    
    # Debug Excel
    df = debug_excel_file()
    if df is None:
        return
    
    # Debug folders
    existing_folders = debug_existing_folders()
    
    print(f"\nPROCESSING ANALYSIS")
    print("-" * 30)
    
    created_count = 0
    skipped_count = 0
    error_count = 0
    
    for index, row in df.iterrows():
        folder_name = str(row.get('Folder_Name', '')).strip()
        common_name = str(row.get('Common_Name', '')).strip()
        
        print(f"\nRow {index+1}: {folder_name}")
        
        # Check if folder name is valid
        if not folder_name or folder_name.lower() in ['nan', 'none', '']:
            print(f"  ❌ SKIP: No folder name")
            skipped_count += 1
            continue
        
        # Check if folder exists or can be created
        folder_path = os.path.join(DATASET_PATH, folder_name)
        
        try:
            # Create folder structure
            os.makedirs(folder_path, exist_ok=True)
            os.makedirs(os.path.join(folder_path, 'images'), exist_ok=True)
            os.makedirs(os.path.join(folder_path, 'sounds'), exist_ok=True)
            
            # Create JSON
            json_file_path = os.path.join(folder_path, f"{folder_name}_info.json")
            
            # Simple JSON structure for debugging
            json_data = {
                "basic_info": {
                    "common_name": common_name,
                    "scientific_name": str(row.get('Scientific_Name', '')).strip(),
                    "species_code": folder_name.split('.')[0] if '.' in folder_name else str(index+1).zfill(3)
                },
                "physical_characteristics": {
                    "description": str(row.get('Description', '')).strip()
                },
                "habitat": {
                    "primary_habitat": str(row.get('Habitat', '')).strip()
                },
                "sounds": {
                    "song_description": str(row.get('Sound_Description', '')).strip()
                },
                "dataset_info": {
                    "folder_name": folder_name,
                    "excel_row": index + 2,
                    "created_date": datetime.now().isoformat()
                }
            }
            
            # Save JSON
            with open(json_file_path, 'w', encoding='utf-8') as f:
                json.dump(json_data, f, indent=2, ensure_ascii=False)
            
            print(f"  ✅ SUCCESS: Created {folder_name}_info.json")
            created_count += 1
            
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            error_count += 1
    
    print(f"\nFINAL SUMMARY")
    print("=" * 30)
    print(f"✅ Created: {created_count}")
    print(f"⏭️  Skipped: {skipped_count}")
    print(f"❌ Errors: {error_count}")
    print(f"📊 Total rows: {len(df)}")

def quick_fix_create_all_folders():
    """Create all 200 numbered folders if they don't exist."""
    
    print(f"\nCREATING ALL 200 BIRD FOLDERS")
    print("=" * 50)
    
    bird_names = [
        "Black_footed_Albatross", "Laysan_Albatross", "Sooty_Albatross", "Groove_billed_Ani",
        "Crested_Auklet", "Least_Auklet", "Parakeet_Auklet", "Rhinoceros_Auklet",
        "Brewer_Blackbird", "Red_winged_Blackbird", "Rusty_Blackbird", "Yellow_headed_Blackbird",
        "Bobolink", "Indigo_Bunting", "Lazuli_Bunting", "Painted_Bunting",
        "Cardinal", "Spotted_Catbird", "Gray_Catbird", "Yellow_breasted_Chat",
        "Eastern_Towhee", "Chuck_will_Widow", "Brandt_Cormorant", "Red_faced_Cormorant",
        "Pelagic_Cormorant", "Bronzed_Cowbird", "Shiny_Cowbird", "Brown_Creeper",
        "American_Crow", "Fish_Crow", "Black_billed_Cuckoo", "Mangrove_Cuckoo",
        "Yellow_billed_Cuckoo", "Gray_crowned_Rosy_Finch", "Purple_Finch", "Northern_Flicker",
        "Acadian_Flycatcher", "Great_Crested_Flycatcher", "Least_Flycatcher", "Olive_sided_Flycatcher",
        "Scissor_tailed_Flycatcher", "Vermilion_Flycatcher", "Yellow_bellied_Flycatcher", "Frigatebird",
        "Northern_Fulmar", "Gadwall", "American_Goldfinch", "European_Goldfinch",
        "Boat_tailed_Grackle", "Eared_Grebe", "Horned_Grebe", "Pied_billed_Grebe",
        "Western_Grebe", "Blue_Grosbeak", "Evening_Grosbeak", "Pine_Grosbeak",
        "Rose_breasted_Grosbeak", "Pigeon_Guillemot", "California_Gull", "Glaucous_winged_Gull",
        "Heermann_Gull", "Herring_Gull", "Ivory_Gull", "Ring_billed_Gull",
        "Slaty_backed_Gull", "Western_Gull", "Anna_Hummingbird", "Ruby_throated_Hummingbird",
        "Rufous_Hummingbird", "Green_Violetear", "Long_tailed_Jaeger", "Pomarine_Jaeger",
        "Blue_Jay", "Florida_Jay", "Green_Jay", "Dark_eyed_Junco",
        "Tropical_Kingbird", "Gray_Kingbird", "Belted_Kingfisher", "Green_Kingfisher",
        "Pied_Kingfisher", "Ringed_Kingfisher", "White_breasted_Kingfisher", "Red_legged_Kittiwake",
        "Horned_Lark", "Pacific_Loon", "Mallard", "Western_Meadowlark",
        "Hooded_Merganser", "Red_breasted_Merganser", "Mockingbird", "Nighthawk",
        "Clark_Nutcracker", "White_breasted_Nuthatch", "Baltimore_Oriole", "Hooded_Oriole",
        "Orchard_Oriole", "Scott_Oriole", "Ovenbird", "Brown_Pelican",
        "White_Pelican", "Western_Wood_Pewee", "Sayornis", "American_Pipit",
        "Whip_poor_Will", "Horned_Puffin", "Common_Raven", "White_necked_Raven",
        "American_Redstart", "Geococcyx", "Loggerhead_Shrike", "Great_Grey_Shrike",
        "Baird_Sparrow", "Black_throated_Sparrow", "Brewer_Sparrow", "Chipping_Sparrow",
        "Clay_colored_Sparrow", "House_Sparrow", "Field_Sparrow", "Fox_Sparrow",
        "Grasshopper_Sparrow", "Harris_Sparrow", "Henslow_Sparrow", "Le_Conte_Sparrow",
        "Lincoln_Sparrow", "Nelson_Sharp_tailed_Sparrow", "Savannah_Sparrow", "Seaside_Sparrow",
        "Song_Sparrow", "Tree_Sparrow", "Vesper_Sparrow", "White_crowned_Sparrow",
        "White_throated_Sparrow", "Cape_Glossy_Starling", "Bank_Swallow", "Barn_Swallow",
        "Cliff_Swallow", "Tree_Swallow", "Scarlet_Tanager", "Summer_Tanager",
        "Artic_Tern", "Black_Tern", "Caspian_Tern", "Common_Tern",
        "Elegant_Tern", "Forsters_Tern", "Least_Tern", "Green_tailed_Towhee",
        "Brown_Thrasher", "Sage_Thrasher", "Black_capped_Vireo", "Blue_headed_Vireo",
        "Philadelphia_Vireo", "Red_eyed_Vireo", "Warbling_Vireo", "White_eyed_Vireo",
        "Yellow_throated_Vireo", "Bay_breasted_Warbler", "Black_and_white_Warbler", "Black_throated_Blue_Warbler",
        "Blue_winged_Warbler", "Canada_Warbler", "Cape_May_Warbler", "Cerulean_Warbler",
        "Chestnut_sided_Warbler", "Golden_winged_Warbler", "Hooded_Warbler", "Kentucky_Warbler",
        "Magnolia_Warbler", "Mourning_Warbler", "Myrtle_Warbler", "Nashville_Warbler",
        "Orange_crowned_Warbler", "Palm_Warbler", "Pine_Warbler", "Prairie_Warbler",
        "Prothonotary_Warbler", "Swainson_Warbler", "Tennessee_Warbler", "Wilson_Warbler",
        "Worm_eating_Warbler", "Yellow_Warbler", "Northern_Waterthrush", "Louisiana_Waterthrush",
        "Bohemian_Waxwing", "Cedar_Waxwing", "American_Three_toed_Woodpecker", "Pileated_Woodpecker",
        "Red_bellied_Woodpecker", "Red_cockaded_Woodpecker", "Red_headed_Woodpecker", "Downy_Woodpecker",
        "Bewick_Wren", "Cactus_Wren", "Carolina_Wren", "House_Wren",
        "Marsh_Wren", "Rock_Wren", "Winter_Wren", "Common_Yellowthroat"
    ]
    
    os.makedirs(DATASET_PATH, exist_ok=True)
    
    created_folders = 0
    for i, bird_name in enumerate(bird_names, 1):
        folder_name = f"{i:03d}.{bird_name}"
        folder_path = os.path.join(DATASET_PATH, folder_name)
        
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            os.makedirs(os.path.join(folder_path, 'images'))
            os.makedirs(os.path.join(folder_path, 'sounds'))
            created_folders += 1
            print(f"✅ Created: {folder_name}")
    
    print(f"\n📁 Created {created_folders} new folders")
    print(f"📁 Total folders now: {len(os.listdir(DATASET_PATH))}")

def main():
    """Main debugging function."""
    
    choice = input("""
🔍 DEBUGGING OPTIONS:

1. Debug Excel file (see what data we have)
2. Debug existing folders (see what folders exist)  
3. Debug full processing (detailed step-by-step)
4. Create all 200 bird folders (if missing)
5. Run debug processing after creating folders
6. Exit

Choose (1-6): """).strip()
    
    if choice == '1':
        debug_excel_file()
    elif choice == '2':
        debug_existing_folders()
    elif choice == '3':
        debug_processing()
    elif choice == '4':
        quick_fix_create_all_folders()
    elif choice == '5':
        quick_fix_create_all_folders()
        debug_processing()
    elif choice == '6':
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()