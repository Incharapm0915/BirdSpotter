#!/usr/bin/env python3
"""
create_bird_metadata.py
Creates the missing metadata files for bird identification model
- bird_data/labels.json
- bird_data/class_mapping.json  
- bird_data/bird_species.json
"""

import json
import os
from pathlib import Path

def create_bird_metadata():
    """Create all metadata files based on your image_class_indices.json"""
    
    print("🐦 CREATING BIRD METADATA FILES")
    print("=" * 60)
    
    # Create bird_data directory
    os.makedirs('bird_data', exist_ok=True)
    print("✅ Created bird_data/ directory")
    
    # Load existing class indices if available
    class_indices = {}
    if os.path.exists('image_class_indices.json'):
        with open('image_class_indices.json', 'r', encoding='utf-8') as f:
            class_indices = json.load(f)
        print(f"✅ Loaded {len(class_indices)} classes from image_class_indices.json")
    else:
        print("⚠️ image_class_indices.json not found, creating default classes")
        # Create default based on your 226 classes
        class_indices = create_default_class_indices()
    
    # 1. Create labels.json
    print("\n📝 Creating labels.json...")
    labels = []
    for class_name in sorted(class_indices.keys(), key=lambda x: class_indices[x]):
        if '.' in class_name:
            # Extract bird name from "001.Black_footed_Albatross" format
            bird_name = class_name.split('.', 1)[1].replace('_', ' ')
        else:
            bird_name = class_name.replace('_', ' ')
        labels.append(bird_name)
    
    with open('bird_data/labels.json', 'w', encoding='utf-8') as f:
        json.dump(labels, f, indent=2, ensure_ascii=False)
    print(f"✅ Created labels.json with {len(labels)} bird species")
    
    # 2. Create class_mapping.json
    print("\n📝 Creating class_mapping.json...")
    class_to_name = {}
    name_to_class = {}
    
    for class_name, idx in class_indices.items():
        if '.' in class_name:
            bird_name = class_name.split('.', 1)[1].replace('_', ' ')
        else:
            bird_name = class_name.replace('_', ' ')
        
        class_to_name[str(idx)] = bird_name
        name_to_class[bird_name] = idx
    
    class_mapping = {
        "class_to_name": class_to_name,
        "name_to_class": name_to_class,
        "num_classes": len(class_indices)
    }
    
    with open('bird_data/class_mapping.json', 'w', encoding='utf-8') as f:
        json.dump(class_mapping, f, indent=2, ensure_ascii=False)
    print(f"✅ Created class_mapping.json with {len(class_indices)} mappings")
    
    # 3. Create bird_species.json with detailed information
    print("\n📝 Creating bird_species.json...")
    bird_species = create_bird_species_data(class_indices)
    
    with open('bird_data/bird_species.json', 'w', encoding='utf-8') as f:
        json.dump(bird_species, f, indent=2, ensure_ascii=False)
    print(f"✅ Created bird_species.json with detailed info for {len(bird_species)} species")
    
    print("\n✅ All metadata files created successfully!")
    print("\n📁 Created files:")
    print("   - bird_data/labels.json")
    print("   - bird_data/class_mapping.json")
    print("   - bird_data/bird_species.json")
    
    return True

def create_default_class_indices():
    """Create default class indices based on your dataset structure"""
    
    # Your 226 bird species from the dataset
    bird_folders = [
        "001.Black_footed_Albatross", "002.Laysan_Albatross", "003.Sooty_Albatross",
        "004.Groove_billed_Ani", "005.Crested_Auklet", "006.Least_Auklet",
        "007.Parakeet_Auklet", "008.Rhinoceros_Auklet", "009.Brewer_Blackbird",
        "010.Red_winged_Blackbird", "011.Rusty_Blackbird", "012.Yellow_headed_Blackbird",
        "013.Bobolink", "014.Indigo_Bunting", "015.Lazuli_Bunting",
        "016.Painted_Bunting", "017.Cardinal", "018.Spotted_Catbird",
        "019.Gray_Catbird", "020.Yellow_breasted_Chat", "021.Eastern_Towhee",
        "022.Chuck_will_Widow", "023.Brandt_Cormorant", "024.Red_faced_Cormorant",
        "025.Pelagic_Cormorant", "026.Bronzed_Cowbird", "027.Shiny_Cowbird",
        "028.Brown_Creeper", "029.American_Crow", "030.Fish_Crow",
        "031.Black_billed_Cuckoo", "032.Mangrove_Cuckoo", "033.Yellow_billed_Cuckoo",
        "034.Gray_crowned_Rosy_Finch", "035.Purple_Finch", "036.Northern_Flicker",
        "037.Acadian_Flycatcher", "038.Great_Crested_Flycatcher", "039.Least_Flycatcher",
        "040.Olive_sided_Flycatcher", "041.Scissor_tailed_Flycatcher", "042.Vermilion_Flycatcher",
        "043.Yellow_bellied_Flycatcher", "044.Frigatebird", "045.Northern_Fulmar",
        "046.Gadwall", "047.American_Goldfinch", "048.European_Goldfinch",
        "049.Boat_tailed_Grackle", "050.Eared_Grebe", "051.Horned_Grebe",
        "052.Pied_billed_Grebe", "053.Western_Grebe", "054.Blue_Grosbeak",
        "055.Evening_Grosbeak", "056.Pine_Grosbeak", "057.Rose_breasted_Grosbeak",
        "058.Pigeon_Guillemot", "059.California_Gull", "060.Glaucous_winged_Gull",
        "061.Heermann_Gull", "062.Herring_Gull", "063.Ivory_Gull",
        "064.Ring_billed_Gull", "065.Slaty_backed_Gull", "066.Western_Gull",
        "067.Anna_Hummingbird", "068.Ruby_throated_Hummingbird", "069.Rufous_Hummingbird",
        "070.Green_Violetear", "071.Long_tailed_Jaeger", "072.Pomarine_Jaeger",
        "073.Blue_Jay", "074.Florida_Jay", "075.Green_Jay",
        "076.Dark_eyed_Junco", "077.Tropical_Kingbird", "078.Gray_Kingbird",
        "079.Belted_Kingfisher", "080.Green_Kingfisher", "081.Pied_Kingfisher",
        "082.Ringed_Kingfisher", "083.White_breasted_Kingfisher", "084.Red_legged_Kittiwake",
        "085.Horned_Lark", "086.Pacific_Loon", "087.Mallard",
        "088.Western_Meadowlark", "089.Hooded_Merganser", "090.Red_breasted_Merganser",
        "091.Mockingbird", "092.Nighthawk", "093.Clark_Nutcracker",
        "094.White_breasted_Nuthatch", "095.Baltimore_Oriole", "096.Hooded_Oriole",
        "097.Orchard_Oriole", "098.Scott_Oriole", "099.Ovenbird",
        "100.Brown_Pelican", "101.White_Pelican", "102.Western_Wood_Pewee",
        "103.Sayornis", "104.American_Pipit", "105.Whip_poor_Will",
        "106.Horned_Puffin", "107.Common_Raven", "108.White_necked_Raven",
        "109.American_Redstart", "110.Geococcyx", "111.Loggerhead_Shrike",
        "112.Great_Grey_Shrike", "113.Baird_Sparrow", "114.Black_throated_Sparrow",
        "115.Brewer_Sparrow", "116.Chipping_Sparrow", "117.Clay_colored_Sparrow",
        "118.House_Sparrow", "119.Field_Sparrow", "120.Fox_Sparrow",
        "121.Grasshopper_Sparrow", "122.Harris_Sparrow", "123.Henslow_Sparrow",
        "124.Le_Conte_Sparrow", "125.Lincoln_Sparrow", "126.Nelson_Sharp_tailed_Sparrow",
        "127.Savannah_Sparrow", "128.Seaside_Sparrow", "129.Song_Sparrow",
        "130.Tree_Sparrow", "131.Vesper_Sparrow", "132.White_crowned_Sparrow",
        "133.White_throated_Sparrow", "134.Cape_Glossy_Starling", "135.Bank_Swallow",
        "136.Barn_Swallow", "137.Cliff_Swallow", "138.Tree_Swallow",
        "139.Scarlet_Tanager", "140.Summer_Tanager", "141.Artic_Tern",
        "142.Black_Tern", "143.Caspian_Tern", "144.Common_Tern",
        "145.Elegant_Tern", "146.Forsters_Tern", "147.Least_Tern",
        "148.Green_tailed_Towhee", "149.Brown_Thrasher", "150.Sage_Thrasher",
        "151.Black_capped_Vireo", "152.Blue_headed_Vireo", "153.Philadelphia_Vireo",
        "154.Red_eyed_Vireo", "155.Warbling_Vireo", "156.White_eyed_Vireo",
        "157.Yellow_throated_Vireo", "158.Bay_breasted_Warbler", "159.Black_and_white_Warbler",
        "160.Black_throated_Blue_Warbler", "161.Blue_winged_Warbler", "162.Canada_Warbler",
        "163.Cape_May_Warbler", "164.Cerulean_Warbler", "165.Chestnut_sided_Warbler",
        "166.Golden_winged_Warbler", "167.Hooded_Warbler", "168.Kentucky_Warbler",
        "169.Magnolia_Warbler", "170.Mourning_Warbler", "171.Myrtle_Warbler",
        "172.Nashville_Warbler", "173.Orange_crowned_Warbler", "174.Palm_Warbler",
        "175.Pine_Warbler", "176.Prairie_Warbler", "177.Prothonotary_Warbler",
        "178.Swainson_Warbler", "179.Tennessee_Warbler", "180.Wilson_Warbler",
        "181.Worm_eating_Warbler", "182.Yellow_Warbler", "183.Northern_Waterthrush",
        "184.Louisiana_Waterthrush", "185.Bohemian_Waxwing", "186.Cedar_Waxwing",
        "187.American_Three_toed_Woodpecker", "188.Pileated_Woodpecker", "189.Red_bellied_Woodpecker",
        "190.Red_cockaded_Woodpecker", "191.Red_headed_Woodpecker", "192.Downy_Woodpecker",
        "193.Bewick_Wren", "194.Cactus_Wren", "195.Carolina_Wren",
        "196.House_Wren", "197.Marsh_Wren", "198.Rock_Wren",
        "199.Winter_Wren", "200.Common_Yellowthroat",
        # Additional Indian birds from your dataset
        "Asian-Green-Bee-Eater", "Brown-Headed-Barbet", "Cattle-Egret",
        "Common-Kingfisher", "Common-Myna", "Common-Rosefinch",
        "Common-Tailorbird", "Forest-Wagtail", "Gray-Wagtail",
        "Hoopoe", "House-Crow", "Indian-Grey-Hornbill",
        "Indian-Peacock", "Indian-Pitta", "Indian-Roller",
        "Jungle-Babbler", "Northern-Lapwing", "Red-Wattled-Lapwing",
        "Ruddy-Shelduck", "Rufous-Treepie", "Sarus-Crane",
        "White-Breasted-Kingfisher", "White-Breasted-Waterhen", "White-Wagtail"
    ]
    
    # Create class indices
    class_indices = {folder: idx for idx, folder in enumerate(bird_folders)}
    return class_indices

def create_bird_species_data(class_indices):
    """Create detailed bird species information"""
    
    bird_species = {}
    
    # Bird family classifications
    bird_families = {
        "Albatross": "Diomedeidae",
        "Blackbird": "Icteridae",
        "Bunting": "Emberizidae",
        "Cardinal": "Cardinalidae",
        "Cormorant": "Phalacrocoracidae",
        "Crow": "Corvidae",
        "Cuckoo": "Cuculidae",
        "Finch": "Fringillidae",
        "Flycatcher": "Tyrannidae",
        "Goldfinch": "Fringillidae",
        "Grebe": "Podicipedidae",
        "Grosbeak": "Cardinalidae",
        "Gull": "Laridae",
        "Hummingbird": "Trochilidae",
        "Jay": "Corvidae",
        "Kingfisher": "Alcedinidae",
        "Lark": "Alaudidae",
        "Loon": "Gaviidae",
        "Merganser": "Anatidae",
        "Oriole": "Icteridae",
        "Pelican": "Pelecanidae",
        "Puffin": "Alcidae",
        "Raven": "Corvidae",
        "Sparrow": "Passeridae",
        "Swallow": "Hirundinidae",
        "Tanager": "Thraupidae",
        "Tern": "Laridae",
        "Vireo": "Vireonidae",
        "Warbler": "Parulidae",
        "Waxwing": "Bombycillidae",
        "Woodpecker": "Picidae",
        "Wren": "Troglodytidae"
    }
    
    # Common habitats
    habitats = {
        "forest": ["Woodpecker", "Warbler", "Vireo", "Flycatcher", "Nuthatch"],
        "wetland": ["Grebe", "Heron", "Duck", "Merganser", "Loon"],
        "grassland": ["Sparrow", "Meadowlark", "Bunting", "Lark"],
        "coastal": ["Albatross", "Gull", "Tern", "Pelican", "Cormorant"],
        "urban": ["Sparrow", "Crow", "Pigeon", "Myna", "Starling"],
        "mountain": ["Finch", "Junco", "Nutcracker", "Grosbeak"]
    }
    
    for class_name in class_indices.keys():
        # Extract bird name
        if '.' in class_name:
            bird_name = class_name.split('.', 1)[1].replace('_', ' ')
        else:
            bird_name = class_name.replace('_', ' ').replace('-', ' ')
        
        # Determine family
        family = "Unknown"
        for key, fam in bird_families.items():
            if key.lower() in bird_name.lower():
                family = fam
                break
        
        # Determine habitat
        habitat = "Various habitats"
        for hab, birds in habitats.items():
            for bird_type in birds:
                if bird_type.lower() in bird_name.lower():
                    habitat = hab.capitalize()
                    break
        
        # Create species entry
        bird_species[bird_name] = {
            "scientific_name": f"{bird_name.replace(' ', '_').lower()}",
            "family": family,
            "habitat": [habitat],
            "diet": ["Seeds", "Insects", "Fruits"],  # Default diet
            "size": "Medium",
            "migration": "Varies",
            "conservation_status": "Least Concern",
            "distinctive_features": [
                f"Distinctive {bird_name.lower()} features",
                "Unique plumage pattern",
                "Characteristic call"
            ],
            "call_description": f"Typical {bird_name.lower()} call",
            "nesting": "Varies by habitat",
            "eggs": "2-6 eggs typical",
            "range": "Found in suitable habitats",
            "interesting_facts": [
                f"{bird_name} is a fascinating bird species",
                "Well adapted to its environment",
                "Important part of the ecosystem"
            ]
        }
        
        # Add specific information for known species
        if "Albatross" in bird_name:
            bird_species[bird_name].update({
                "habitat": ["Open ocean", "Coastal areas"],
                "diet": ["Fish", "Squid", "Crustaceans"],
                "size": "Large",
                "migration": "Highly migratory",
                "distinctive_features": ["Long narrow wings", "Excellent glider", "Tube nose"],
                "range": "Pacific and Atlantic Oceans"
            })
        elif "Hummingbird" in bird_name:
            bird_species[bird_name].update({
                "habitat": ["Gardens", "Forest edges", "Meadows"],
                "diet": ["Nectar", "Small insects", "Tree sap"],
                "size": "Very small",
                "migration": "Long-distance migrant",
                "distinctive_features": ["Iridescent plumage", "Rapid wing beat", "Hovering ability"],
                "range": "Americas"
            })
        elif "Woodpecker" in bird_name:
            bird_species[bird_name].update({
                "habitat": ["Forests", "Woodlands", "Parks"],
                "diet": ["Insects", "Larvae", "Nuts", "Berries"],
                "size": "Small to large",
                "migration": "Mostly resident",
                "distinctive_features": ["Strong bill", "Zygodactyl feet", "Stiff tail feathers"],
                "nesting": "Cavity nester",
                "range": "Worldwide except Australia"
            })
        elif "Jay" in bird_name:
            bird_species[bird_name].update({
                "family": "Corvidae",
                "habitat": ["Forests", "Parks", "Suburban areas"],
                "diet": ["Nuts", "Seeds", "Insects", "Small animals"],
                "size": "Medium",
                "migration": "Partial migrant",
                "distinctive_features": ["Intelligent", "Bold", "Crest", "Bright plumage"],
                "range": "North America"
            })
        elif "Sparrow" in bird_name:
            bird_species[bird_name].update({
                "habitat": ["Grasslands", "Fields", "Urban areas"],
                "diet": ["Seeds", "Grains", "Insects"],
                "size": "Small",
                "migration": "Varies by species",
                "distinctive_features": ["Conical bill", "Streaked plumage", "Ground forager"],
                "nesting": "Cup nest in vegetation",
                "range": "Worldwide"
            })
        elif "Peacock" in bird_name or "Indian-Peacock" in class_name:
            bird_species[bird_name].update({
                "scientific_name": "Pavo cristatus",
                "family": "Phasianidae",
                "habitat": ["Forests", "Grasslands", "Cultivated areas"],
                "diet": ["Seeds", "Insects", "Small reptiles", "Fruits"],
                "size": "Large",
                "migration": "Non-migratory",
                "conservation_status": "Least Concern",
                "distinctive_features": ["Elaborate tail display", "Iridescent plumage", "Crown of feathers"],
                "range": "Indian subcontinent",
                "interesting_facts": [
                    "National bird of India",
                    "Males perform elaborate courtship displays",
                    "Can fly despite their size"
                ]
            })
    
    return bird_species

if __name__ == "__main__":
    create_bird_metadata()
    
    print("\n🎉 Success! You can now run model_deployment.py")
    print("The metadata files will be used for:")
    print("  - Flutter app bird name display")
    print("  - Model class mapping")
    print("  - Bird information in the app")